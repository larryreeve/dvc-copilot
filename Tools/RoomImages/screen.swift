import Vision
import Foundation

// Automated rejection is supplemental. A reviewer still checks small print,
// personal items, reflections and image quality before approving the exact file.
let regions = try JSONDecoder().decode([String: [Double]].self, from: Data(CommandLine.arguments[1].utf8))
for (name, bounds) in regions {
    var art = CGRect.null
    if bounds.count == 4 {
        art = CGRect(x: bounds[0], y: bounds[1], width: bounds[2], height: bounds[3])
        guard CGRect(x: 0, y: 0, width: 1, height: 1).contains(art), art.width * art.height < 0.2 else { exit(1) }
    }
    let ocr = VNRecognizeTextRequest()
    ocr.recognitionLevel = .accurate
    ocr.minimumTextHeight = 0.007
    let faces = VNDetectFaceRectanglesRequest()
    let people = VNDetectHumanRectanglesRequest()
    try VNImageRequestHandler(url: URL(fileURLWithPath: name)).perform([ocr, faces, people])
    guard ocr.results?.allSatisfy({ art.contains($0.boundingBox) }) == true, faces.results?.isEmpty == true, people.results?.isEmpty == true else {
        print("Rejected \(name) for possible text or people")
        exit(1)
    }
}
