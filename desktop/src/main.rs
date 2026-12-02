#![cfg_attr(
    all(target_os = "windows", not(debug_assertions)),
    windows_subsystem = "windows"
)]

#[cfg(target_os = "linux")]
mod linux_temp;

fn main() {
    if std::env::args_os().nth(1).is_some_and(|arg| arg == "--asset-vault-worker") {
        let code = if agent_desktop::wallet::worker::run().is_ok() { 0 } else { 1 };
        std::process::exit(code);
    }
    #[cfg(target_os = "linux")]
    if let Err(error) = linux_temp::ensure() {
        eprintln!("desktop_temporary_storage_unavailable: {error}");
        std::process::exit(1);
    }
    agent_desktop::application::run(tauri::generate_context!());
}
