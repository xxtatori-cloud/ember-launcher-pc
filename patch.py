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

# 7. launcher/src/account.rs: play offline without a Microsoft account when the owner gate refuses
s = read('launcher/src/account.rs')
old = '''pub fn session_for_game(game_home: &Path) -> Result<GameSession, NoOwner> {
    let mut accounts = Accounts::load();
    let pass = launch_for_game(
        &Endpoints::live(),
        client_id().as_deref(),
        store(),
        &mut accounts,
    )?;
'''
new = '''pub fn session_for_game(game_home: &Path) -> Result<GameSession, NoOwner> {
    let mut accounts = Accounts::load();
    // Ember Launcher PC: without an account that owns the game, play offline.
    let pass = match launch_for_game(
        &Endpoints::live(),
        client_id().as_deref(),
        store(),
        &mut accounts,
    ) {
        Ok(pass) => pass,
        Err(_) => return Ok(GameSession::default()),
    };
'''
assert old in s, 'account session_for_game'
s = s.replace(old, new)
old = '''pub const NEEDS_OWNER: &str =
    "Sign in with a Microsoft account that owns Minecraft: Java Edition to play";'''
new = '''pub const NEEDS_OWNER: &str =
    "Online servers need a Microsoft account that owns Minecraft: Java Edition";'''
assert old in s, 'account NEEDS_OWNER'
s = s.replace(old, new)
write('launcher/src/account.rs', s)

# 8. launcher/src/owner_page.rs: no Microsoft sign-in gate
s = read('launcher/src/owner_page.rs')
old = '''    pub(crate) fn asking_owner(&self) -> bool {
        (!horizon_launcher::developer_offline::selected() || sign_in_preview())
            && (self.owner == Some(false) || sign_in_preview())
            && (self.owner_screen_open || !self.settings.owner_notice_seen || sign_in_preview())
            && !self.asking_consent()
            && self.opening.is_none()
    }
'''
new = '''    pub(crate) fn asking_owner(&self) -> bool {
        // Ember Launcher PC: no Microsoft account is needed to play.
        false
    }
'''
assert old in s, 'owner asking_owner'
s = s.replace(old, new)
write('launcher/src/owner_page.rs', s)

# 9. launcher/src/main.rs: Play prepares the game without an owner
s = read('launcher/src/main.rs')
old = '''fn play_press(prepared: bool, owner: Option<bool>, busy: bool) -> PlayPress {
    match (prepared, owner) {
        _ if busy => PlayPress::Nothing,
        (true, _) => PlayPress::Play,
        (false, Some(true)) => PlayPress::PrepareThenPlay,
        (false, _) => PlayPress::Nothing,
    }
}
'''
new = '''fn play_press(prepared: bool, owner: Option<bool>, busy: bool) -> PlayPress {
    // Ember Launcher PC: Play downloads and prepares the game for everyone.
    let _ = owner;
    match prepared {
        _ if busy => PlayPress::Nothing,
        true => PlayPress::Play,
        false => PlayPress::PrepareThenPlay,
    }
}
'''
assert old in s, 'main play_press'
s = s.replace(old, new)
old = '"Not prepared. Sign in with the Microsoft account that owns Minecraft {version} first.",'
new = '"Not prepared. Play downloads and prepares Minecraft {version}.",'
assert old in s, 'main prepare text'
s = s.replace(old, new)
write('launcher/src/main.rs', s)

# 10. launcher/src/backend.rs: download Minecraft's files from Mojang without an account
s = read('launcher/src/backend.rs')
start = s.index('fn download_for(\n')
end = s.index('\n/// The Java home for this version', start)
new = '''fn download_for(
    pins: &sources::Pins,
    dir: &Path,
    _pass: Result<account::Launch, account::NoOwner>,
    _signed_in: bool,
    fetch: sources::Fetch,
    log: &dyn Fn(String),
) -> Result<(), String> {
    // Ember Launcher PC: Minecraft's files come from Mojang's public servers, no account needed.
    let v = &pins.version;
    let os = match sources::Os::current() {
        sources::Os::Linux => "linux",
        sources::Os::MacOs => "osx",
        sources::Os::Windows => "windows",
    };
    mojang::download(pins, dir, os, 8, fetch, &mojang::CANCEL, log).map_err(|e| {
        format!("\\n  • Ember Launcher tried to download {v} from Mojang, but: {e}")
    })
}
'''
s = s[:start] + new + s[end:]
write('launcher/src/backend.rs', s)
print('offline patched')

# 11. launcher/src/backend.rs: Play always downloads and checks Minecraft's files from Mojang
s = read('launcher/src/backend.rs')
start = s.index('    let minecraft = {\n')
end = s.index('    let manifest = minecraft\n', start)
new = '''    let minecraft = {
        let pins = read_json(&dir.join("research-lock.json"))
            .and_then(|lock| sources::Pins::read(&lock))
            .ok_or("The version's research-lock.json doesn't pin the Minecraft files")?;
        let own = data_dir().join("minecraft");
        let fetch = |url: &str| -> Result<Vec<u8>, String> {
            let mut body = Vec::new();
            get(url)?
                .into_reader()
                .read_to_end(&mut body)
                .map_err(|e| e.to_string())?;
            Ok(body)
        };
        // Ember Launcher PC: Play downloads Minecraft's files from Mojang and checks them first.
        download_for_owner(&pins, &own, &fetch, log)
            .map_err(|e| e.trim_start_matches("\\n  • ").to_string())?;
        own
    };
'''
s = s[:start] + new + s[end:]
write('launcher/src/backend.rs', s)

# 12. launcher/src/backend.rs: download_for_owner needs no account
s = read('launcher/src/backend.rs')
old = '''    let mut accounts = account::Accounts::load();
    // Any account that owns the game may download it (`launch`), not only the one that plays.
    let pass = account::launch(
        &account::Endpoints::live(),
        account::client_id().as_deref(),
        account::store(),
        &mut accounts,
    );
    if let Err(e) = accounts.save_renewed() {
        log(format!("Horizon: the accounts are not saved: {e}"));
    }
    download_for(pins, dir, pass, !accounts.accounts.is_empty(), fetch, log)
'''
new = '''    // Ember Launcher PC: no account is needed to download Minecraft from Mojang.
    let v = &pins.version;
    let os = match sources::Os::current() {
        sources::Os::Linux => "linux",
        sources::Os::MacOs => "osx",
        sources::Os::Windows => "windows",
    };
    mojang::download(pins, dir, os, 8, fetch, &mojang::CANCEL, log)
        .map_err(|e| format!("\\n  • Ember Launcher tried to download {v} from Mojang, but: {e}"))
'''
assert old in s, 'backend download_for_owner'
s = s.replace(old, new)
write('launcher/src/backend.rs', s)
print('play downloads patched')
