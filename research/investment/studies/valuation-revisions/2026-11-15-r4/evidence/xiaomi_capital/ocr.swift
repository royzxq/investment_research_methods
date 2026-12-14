import Foundation
import PDFKit
import Vision
import AppKit
let args = CommandLine.arguments
let doc=PDFDocument(url: URL(fileURLWithPath:args[1]))!
let out=URL(fileURLWithPath:args[2])
let start=args.count>3 ? Int(args[3])! : 1
let end=args.count>4 ? min(Int(args[4])!,doc.pageCount) : doc.pageCount
var output=""
for i in start...end {
 autoreleasepool {
  let page=doc.page(at:i-1)!
  let image=page.thumbnail(of:NSSize(width:1786,height:2526),for:.mediaBox)
  var rect=NSRect(origin:.zero,size:image.size)
  let cg=image.cgImage(forProposedRect:&rect,context:nil,hints:nil)!
  let req=VNRecognizeTextRequest()
  req.recognitionLevel = .accurate
  req.recognitionLanguages=["zh-Hans","en-US"]
  req.usesLanguageCorrection=false
  do {try VNImageRequestHandler(cgImage:cg,options:[:]).perform([req])} catch {print(error)}
  output += "\n\n--- PDF PAGE \(i) ---\n"
  for line in req.results ?? [] {output += (line.topCandidates(1).first?.string ?? "")+"\n"}
  print("OCR page \(i)")
 }
}
try output.write(to:out,atomically:true,encoding:.utf8)
