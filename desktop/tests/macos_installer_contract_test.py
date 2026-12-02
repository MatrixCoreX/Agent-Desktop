"""Verify desktop-owned macOS installer and upgrade contracts."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class MacosInstallerContracts(unittest.TestCase):
    def test_native_image_and_atomic_package_upgrade(self):
        macos_dmg = (ROOT / "scripts/build-macos-dmg.sh").read_text()
        self.assertIn('source "${REPO_ROOT}/runtime/scripts/product_identity.sh"', macos_dmg)
        self.assertIn('-volname "$APP_DISPLAY_NAME"', macos_dmg)
        self.assertIn('hdiutil verify "$OUTPUT_DMG"', macos_dmg)
        self.assertIn('APP_DMG_CREATE_ATTEMPTS', macos_dmg)
        self.assertIn('for ((attempt = 1; attempt <= DMG_CREATE_ATTEMPTS; attempt++))', macos_dmg)
        self.assertIn('rm -f "$OUTPUT_DMG" "$OUTPUT_DMG".*', macos_dmg)
        macos_pkg = (ROOT / "scripts/build-macos-pkg.sh").read_text()
        self.assertIn('agent-desktop.app.zip', macos_pkg)
        self.assertIn('--scripts "${SCRIPTS_DIR}"', macos_pkg)
        self.assertNotIn('--install-location /Applications', macos_pkg)
        self.assertIn('--root "${PAYLOAD_ROOT}"', macos_pkg)
        self.assertNotIn('--component "${APP_BUNDLE}"', macos_pkg)
        macos_postinstall = (ROOT / "scripts/macos-pkg-postinstall.sh").read_text()
        self.assertIn('/usr/bin/codesign --verify --deep --strict "$CANDIDATE"', macos_postinstall)
        self.assertIn('Contents/Resources/embedded-runtime/bundle.json', macos_postinstall)
        self.assertIn('/bin/mv "$BACKUP" "$DESTINATION"', macos_postinstall)
        desktop_runtime = (ROOT / "src/bundled_runtime.rs").read_text()
        self.assertIn("executable_fingerprint", desktop_runtime)
        self.assertIn('.arg("--force")', desktop_runtime)


if __name__ == "__main__":
    unittest.main()
