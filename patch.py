from pathlib import Path


def read(path):
    return Path(path).read_text(encoding='utf-8')


def write(path, text):
    Path(path).write_text(text, encoding='utf-8', newline='\n')


# 1. launcher/build.rs
s = read('launcher/build.rs')
old = 'std::env::var("HORIZON_LAUNCHER_REPOSITORY").unwrap_or_else(|_| "arismoko/horizon".into());'
new = 'std::env::var("HORIZON_LAUNCHER_REPOSITORY").unwrap_or_else(|_| "xxtatori-cloud/ember-launcher-pc".into());'
assert old in s, 'build.rs default repo'
s = s.replace(old, new)
old = '        "arismoko/horizon" => println!("cargo:rustc-cfg=horizon_fork_launcher"),'
new = '        "xxtatori-cloud/ember-launcher-pc" | "arismoko/horizon" => {\n            println!("cargo:rustc-cfg=horizon_fork_launcher")\n        }'
assert old in s, 'build.rs cfg arm'
s = s.replace(old, new)
old = 'let icon = if repository == "arismoko/horizon" {'
new = 'let icon = if repository == "xxtatori-cloud/ember-launcher-pc" || repository == "arismoko/horizon" {'
assert old in s, 'build.rs icon'
s = s.replace(old, new)
old = '''        if repository == "arismoko/horizon" {
            resource.set("FileDescription", "Horizon Fork Launcher (arismoko)");
            resource.set("ProductName", "Horizon Fork Launcher (arismoko)");
            resource.set("InternalName", "horizon-fork-launcher");
            resource.set("OriginalFilename", "horizon-fork-launcher.exe");
        }'''
new = '''        if repository == "xxtatori-cloud/ember-launcher-pc" || repository == "arismoko/horizon" {
            resource.set("FileDescription", "Ember Launcher");
            resource.set("ProductName", "Ember Launcher");
            resource.set("InternalName", "ember-launcher");
            resource.set("OriginalFilename", "ember-launcher.exe");
        }'''
assert old in s, 'build.rs resource'
s = s.replace(old, new)
write('launcher/build.rs', s)

# 2. launcher/src/backend.rs
s = read('launcher/src/backend.rs')
old = 'pub const REPO: &str = "arismoko/horizon";'
new = 'pub const REPO: &str = "xxtatori-cloud/ember-launcher-pc";'
assert old in s, 'backend REPO'
s = s.replace(old, new)
old = 'https://github.com/arismoko/horizon/blob/main/launcher/README.md'
new = 'https://github.com/xxtatori-cloud/ember-launcher-pc/blob/starling/launcher/README.md'
assert old in s, 'backend README_URL'
s = s.replace(old, new)
write('launcher/src/backend.rs', s)

# 3. launcher/src/main.rs: rgb is gpui::rgb, not the private scene::rgb
s = read('launcher/src/main.rs')
old = '.h(px(4. * u)).rounded(px(2. * u)).bg(rgb(0xffe08a)))'
new = '.h(px(4. * u)).rounded(px(2. * u)).bg(gpui::rgb(0xffe08a)))'
assert old in s, 'launcher main rgb'
s = s.replace(old, new)
write('launcher/src/main.rs', s)

# 4. crates/horizon-release-sign/src/lib.rs
s = read('crates/horizon-release-sign/src/lib.rs')
old = '        "arismoko/horizon" => fork,'
new = '        "xxtatori-cloud/ember-launcher-pc" | "arismoko/horizon" => fork,'
assert old in s, 'release-sign arm'
s = s.replace(old, new)
old = '("arismoko/horizon", &fork, &upstream),'
new = '("arismoko/horizon", &fork, &upstream),\n            ("xxtatori-cloud/ember-launcher-pc", &fork, &upstream),'
assert old in s, 'release-sign test pair'
s = s.replace(old, new)
write('crates/horizon-release-sign/src/lib.rs', s)

# 5. crates/horizon-release-sign/fork-release-keys.txt
write(
    'crates/horizon-release-sign/fork-release-keys.txt',
    '# xxtatori-cloud/ember-launcher-pc (Ember Launcher) release verification key, base64 Ed25519 public key only.\n'
    '# Generated for the Ember Launcher PC release; the private key is the RELEASE_SIGNING_KEY\n'
    '# secret of the repository, used by .github/workflows/windows.yml.\n'
    '3YU7b+5ZqhYVYP3lLf45hcXVp43gMQjXywCQeQg5R7Q=\n'
)

# 6. crates/horizon-addresses/src/lib.rs
s = read('crates/horizon-addresses/src/lib.rs')
old = 'pub const FORK_LAUNCHER_ABOUT: &str = "https://github.com/arismoko/horizon";'
new = 'pub const FORK_LAUNCHER_ABOUT: &str = "https://github.com/xxtatori-cloud/ember-launcher-pc";'
assert old in s, 'addresses about'
s = s.replace(old, new)
write('crates/horizon-addresses/src/lib.rs', s)
print('patched')
