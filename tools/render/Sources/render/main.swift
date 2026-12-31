import Foundation
import ImageIO
import LumoraInk
import LumoraNotebook
import LumoraNotebookModel
import UniformTypeIdentifiers

// render <templates folder> [<folder of built zips>]
let arguments = CommandLine.arguments
guard arguments.count > 1 else { fatalError("Give the templates folder.") }
let files = FileManager.default
let templates = URL(fileURLWithPath: arguments[1], isDirectory: true)

for folder in try files.contentsOfDirectory(at: templates, includingPropertiesForKeys: nil)
    .filter({ $0.hasDirectoryPath }).sorted(by: { $0.path < $1.path })
{
    let inside = try files.contentsOfDirectory(at: folder, includingPropertiesForKeys: nil)
    guard let package = inside.first(where: { $0.pathExtension == NotebookFormat.fileExtension }) else {
        fatalError("\(folder.lastPathComponent) has no notebook.")
    }
    let notebook = try NotebookPackage.read(from: package)
    guard notebook.pages.count == 1, let page = notebook.pages.first?.page else {
        fatalError("\(folder.lastPathComponent) does not have one page.")
    }
    // 960 pixels along the longer side.
    let scale = 960 / max(page.size.width, page.size.height)
    guard let image = await PageRenderer.image(of: page, scale: scale, assets: NotebookAssets(package: package).forDrawing()),
        let file = CGImageDestinationCreateWithURL(
            folder.appending(path: "preview.png") as CFURL, UTType.png.identifier as CFString, 1, nil)
    else { fatalError("\(folder.lastPathComponent) could not be drawn.") }
    CGImageDestinationAddImage(file, image, nil)
    guard CGImageDestinationFinalize(file) else { fatalError("\(folder.lastPathComponent) could not be saved.") }

    if arguments.count > 2 {
        let zip = URL(fileURLWithPath: arguments[2]).appending(path: "\(folder.lastPathComponent).zip")
        let place = files.temporaryDirectory.appending(path: UUID().uuidString, directoryHint: .isDirectory)
        try files.createDirectory(at: place, withIntermediateDirectories: true)
        defer { try? files.removeItem(at: place) }
        let found = try NotebookZip.unzip(zip, into: place)
        guard found.count == 1, try NotebookPackage.read(from: found[0]) == notebook else {
            fatalError("\(zip.lastPathComponent) is not the same notebook.")
        }
    }
    print("\(folder.lastPathComponent): \(image.width) by \(image.height)")
}
