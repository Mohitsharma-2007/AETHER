fn main() -> Result<(), Box<dyn std::error::Error>> {
    // Auto-detect protoc if not in PATH (winget install location)
    if std::env::var("PROTOC").is_err() {
        let home = std::env::var("USERPROFILE").unwrap_or_default();
        let winget_protoc = format!(
            "{}\\AppData\\Local\\Microsoft\\WinGet\\Packages\\Google.Protobuf_Microsoft.Winget.Source_8wekyb3d8bbwe\\bin\\protoc.exe",
            home
        );
        if std::path::Path::new(&winget_protoc).exists() {
            std::env::set_var("PROTOC", &winget_protoc);
        }
    }
    tonic_build::compile_protos("../proto/aether.proto")?;
    Ok(())
}
