import Vision
import Foundation

// Automated rejection is supplemental. A reviewer still checks small print,
// personal items, reflections and image quality before approving the exact file.
for name in CommandLine.arguments.dropFirst() {
    let ocr = VNRecognizeTextRequest()
    ocr.recognitionLevel = .accurate
    ocr.minimumTextHeight = 0.007
    let faces = VNDetectFaceRectanglesRequest()
    let people = VNDetectHumanRectanglesRequest()
    try VNImageRequestHandler(url: URL(fileURLWithPath: name)).perform([ocr, faces, people])
    guard ocr.results?.isEmpty == true, faces.results?.isEmpty == true, people.results?.isEmpty == true else {
        print("Rejected \(name) for possible text or people")
        exit(1)
    }
}
