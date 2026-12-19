"""Reload or pause the installed research schedule without cancelling research."""
import argparse
from contextlib import contextmanager
import fcntl
import os
from pathlib import Path
import plistlib
import re
import subprocess

try:
    from .install_research_service import LABEL
    from .research_scheduler import queue_lock
except ImportError:
    from install_research_service import LABEL
    from research_scheduler import queue_lock

ROOT = Path(__file__).resolve().parents[1]


@contextmanager
def _service_control_lock():
    path = ROOT / 'output/locks/research-service.lock'
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a') as stream:
        try:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise RuntimeError('另一个启停命令正在执行，请稍后重试。') from exc
        yield


def _known_calendar(value):
    # Both deployed legacy schedules and the current renderer remain valid.
    # Exact integer checks exclude bool, which compares equal to 0/1 in Python.
    if isinstance(value, dict):
        return (set(value) == {'Hour', 'Minute'}
                and type(value.get('Hour')) is int and value['Hour'] == 5
                and type(value.get('Minute')) is int and value['Minute'] == 0)
    return (isinstance(value, list) and len(value) == 4
            and all(isinstance(item, dict) and set(item) == {'Minute'}
                    and type(item['Minute']) is int and item['Minute'] == minute
                    for item, minute in zip(value, (0, 15, 30, 45))))


def _loaded_service(target):
    current = subprocess.run(['launchctl', 'print', target], capture_output=True,
                             text=True, timeout=30)
    if current.returncode == 0:
        return current.stdout
    if current.returncode == 113 and 'Could not find service' in current.stderr:
        return None
    raise RuntimeError(f'无法确认服务状态：{current.stderr.strip()}')


def manage(action):
    if action not in {'start', 'stop'}:
        raise ValueError('unknown service action')
    domain = f'gui/{os.getuid()}'
    target = f'{domain}/{LABEL}'
    plist = Path.home() / 'Library/LaunchAgents' / f'{LABEL}.plist'
    if action == 'start' and not plist.is_file():
        raise ValueError('研究服务尚未安装，请先按 deploy/README.md 安装。')
    if plist.is_file():
        settings = plistlib.loads(plist.read_bytes())
        if (not isinstance(settings, dict)
                or settings.get('Label') != LABEL
                or settings.get('WorkingDirectory') != str(ROOT)
                or not isinstance(settings.get('ProgramArguments'), list)
                or settings['ProgramArguments'][:2] != ['/bin/zsh', str(ROOT / 'deploy/launchd/run_research.sh')]):
            raise ValueError('已安装 plist 不属于当前仓库，请按 deploy/README.md 重新安装。')
    if action == 'start':
        if (settings.get('RunAtLoad')
                or settings.get('KeepAlive') not in (None, False)
                or not _known_calendar(settings.get('StartCalendarInterval'))
                or 'StartInterval' in settings):
            raise ValueError('已安装 plist 不符合每日05:00排期，请按 deploy/README.md 重新安装。')
    try:
        # Serialize launchctl changes while the shared queue lock excludes research writers.
        with _service_control_lock(), queue_lock(ROOT / 'output/research_queue', shared=True):
            current = _loaded_service(target)
            loaded = current is not None
            if loaded:
                if re.search(r'^\s*(?:pid = [1-9]\d*|state = running)\s*$', current, re.M):
                    raise RuntimeError('研究仍在运行，本次未启停服务；请等待完成后重试。')
                try:
                    subprocess.run(['launchctl', 'bootout', '--wait', target], check=True,
                                   capture_output=True, text=True, timeout=30)
                except subprocess.CalledProcessError:
                    # Another launchctl caller may already have unloaded the service.
                    if action != 'stop' or _loaded_service(target) is not None:
                        raise
            if action == 'stop':
                return '研究定时服务已停止，plist和全部台账保留。' if loaded else '研究定时服务未加载，plist和全部台账保留。'
            subprocess.run(['launchctl', 'enable', target], check=True,
                           capture_output=True, text=True, timeout=30)
            subprocess.run(['launchctl', 'bootstrap', domain, str(plist)], check=True,
                           capture_output=True, text=True, timeout=30)
    except BlockingIOError as exc:
        raise RuntimeError('研究队列正在运行或被占用，本次未启停服务；请稍后重试。') from exc
    return f'研究定时服务已加载，每天北京时间05:00检查，不立即启动研究。\n日志：{ROOT / "output/research_queue/service.log"}'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('start', 'stop'))
    args = parser.parse_args()
    try:
        print(manage(args.action))
    except (ValueError, OSError, RuntimeError, subprocess.SubprocessError) as exc:
        parser.exit(1, f'{exc}\n')


if __name__ == '__main__':
    main()
