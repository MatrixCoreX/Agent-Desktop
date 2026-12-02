use std::{
    env, fs,
    io::{self, Write},
    os::unix::{
        fs::{DirBuilderExt, MetadataExt},
        process::CommandExt,
    },
    path::{Path, PathBuf},
    process::Command,
};

fn probe(directory: &Path) -> io::Result<()> {
    let mut file = tempfile::tempfile_in(directory)?;
    file.write_all(&[0; 64 * 1024])?;
    file.sync_data()
}

fn cache_directory() -> io::Result<PathBuf> {
    let cache = env::var_os("XDG_CACHE_HOME")
        .map(PathBuf::from)
        .filter(|path| path.is_absolute())
        .or_else(|| env::var_os("HOME").map(|home| PathBuf::from(home).join(".cache")))
        .ok_or_else(|| {
            io::Error::new(io::ErrorKind::NotFound, "user cache directory unavailable")
        })?;
    let directory = cache.join("org.agent-runtime.desktop/tmp");
    fs::DirBuilder::new()
        .recursive(true)
        .mode(0o700)
        .create(&directory)?;
    let metadata = fs::symlink_metadata(&directory)?;
    if !metadata.is_dir()
        || metadata.uid() != unsafe { libc::geteuid() }
        || metadata.mode() & 0o077 != 0
    {
        return Err(io::Error::new(
            io::ErrorKind::PermissionDenied,
            "desktop cache directory must be private",
        ));
    }
    Ok(directory)
}

pub fn ensure() -> io::Result<()> {
    let current = env::temp_dir();
    if probe(&current).is_ok() {
        return Ok(());
    }
    let fallback = cache_directory()?;
    if current == fallback {
        return probe(&fallback);
    }
    probe(&fallback)?;
    // Restart before initializing GTK or WebKit so their GLib temporary path
    // is resolved against the new environment on first use.
    Err(Command::new(env::current_exe()?)
        .args(env::args_os().skip(1))
        .env("TMPDIR", fallback)
        .exec())
}
