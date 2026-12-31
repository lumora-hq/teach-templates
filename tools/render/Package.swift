// swift-tools-version: 6.0
import PackageDescription

// Draws every template's preview with Lumora Teach's own code, and so checks that Teach can read
// it. It needs Teach's source beside this repository.
let teach = "../../../teach/apps/ipad/Packages"
let package = Package(
    name: "render",
    platforms: [.macOS(.v15)],
    dependencies: [
        .package(path: "\(teach)/LumoraNotebookModel"),
        .package(path: "\(teach)/LumoraNotebook"),
        .package(path: "\(teach)/LumoraInk"),
    ],
    targets: [
        .executableTarget(name: "render", dependencies: ["LumoraNotebookModel", "LumoraNotebook", "LumoraInk"])
    ]
)
