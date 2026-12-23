def sub(text, old, new, count=1, what=''):
    got = text.count(old)
    assert got == count, f'{what}: expected {count} match(es), got {got}'
    return text.replace(old, new)


# 13. crates/horizon-world/src/living_air.rs: bunny hop keeps the speed and hops again at once
s = read('crates/horizon-world/src/living_air.rs')
s = sub(
    s,
    'pub fn modified_friction(friction: f32, modifier: f32) -> f32 {\n'
    '    (1.0 - (1.0 - friction) * modifier).clamp(0.0, 1.0)\n'
    '}\n',
    '/// Ember Launcher PC: bunny hop. Off unless the player turns it on in Options > Horizon\n'
    '/// Settings > Extras > Bunny hop; the game sets it there (`Game::apply_settings`).\n'
    'pub static BHOP: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(false);\n'
    '\n'
    '/// Whether the bunny hop is on now.\n'
    'pub fn bhop() -> bool {\n'
    '    BHOP.load(std::sync::atomic::Ordering::Relaxed)\n'
    '}\n'
    '\n'
    'pub fn modified_friction(friction: f32, modifier: f32) -> f32 {\n'
    '    (1.0 - (1.0 - friction) * modifier).clamp(0.0, 1.0)\n'
    '}\n',
    what='living_air bhop helper',
)
s = sub(
    s,
    '    let friction = if world.on_ground()? {\n'
    '        let friction = world.block_friction(support)?;\n'
    '        modified_friction(friction, world.friction_modifier()? as f32)\n'
    '    } else {\n'
    '        1.0\n'
    '    };\n',
    '    // Ember Launcher PC: bunny hop. A hop with the jump key held keeps the speed it landed\n'
    '    // with: no ground friction on the tick the player leaves the ground.\n'
    '    let friction = if world.on_ground()?\n'
    '        && !(bhop() && world.is_player_class() && world.jumping())\n'
    '    {\n'
    '        let friction = world.block_friction(support)?;\n'
    '        modified_friction(friction, world.friction_modifier()? as f32)\n'
    '    } else {\n'
    '        1.0\n'
    '    };\n',
    what='living_air travel friction',
)
write('crates/horizon-world/src/living_air.rs', s)

# 14. crates/horizon-client/src/motion/environment.rs: bunny hop hops again the moment it lands
s = read('crates/horizon-client/src/motion/environment.rs')
s = sub(
    s,
    '        } else if (on_ground || in_water && height <= threshold) && self.player.no_jump_delay == 0 {\n'
    '            self.jump_from_ground()?;\n'
    '            self.player.no_jump_delay = 10;\n'
    '        }\n',
    '        } else if (on_ground || in_water && height <= threshold) && self.player.no_jump_delay == 0 {\n'
    '            self.jump_from_ground()?;\n'
    '            // Ember Launcher PC: with bunny hop on, the next hop starts at once.\n'
    '            self.player.no_jump_delay = if horizon_world::living_air::bhop() { 0 } else { 10 };\n'
    '        }\n',
    what='motion jump_phase bhop',
)
write('crates/horizon-client/src/motion/environment.rs', s)

# 15. crates/horizon-client/src/game/interface/render_settings.rs: apply the Bunny hop switch
s = read('crates/horizon-client/src/game/interface/render_settings.rs')
s = sub(
    s,
    '        self.bind_mod_mappings();\n'
    "        // A paused menu's kept blurred frame shows the world as the old settings drew it.\n",
    '        self.bind_mod_mappings();\n'
    '        // Ember Launcher PC: bunny hop follows the Extras switch.\n'
    '        horizon_world::living_air::BHOP.store(\n'
    '            self.settings.extras.bhop,\n'
    '            std::sync::atomic::Ordering::Relaxed,\n'
    '        );\n'
    "        // A paused menu's kept blurred frame shows the world as the old settings drew it.\n",
    what='apply_settings bhop',
)
write('crates/horizon-client/src/game/interface/render_settings.rs', s)

# 16. crates/horizon-client-render/src/extras.rs: the Bunny hop extra
s = read('crates/horizon-client-render/src/extras.rs')
s = sub(
    s,
    '    /// Make /pregen available in single-player and hosted LAN worlds.\n'
    '    pub pregen: bool,\n',
    '    /// Make /pregen available in single-player and hosted LAN worlds.\n'
    '    pub pregen: bool,\n'
    '    /// Ember Launcher PC: bunny hop, holding jump hops again the moment the player lands and\n'
    '    /// keeps the speed of the hop before.\n'
    '    pub bhop: bool,\n',
    what='extras bhop field',
)
s = sub(
    s,
    '            pack_browser: false,\n'
    '            pregen: false,\n'
    '            fullbright: false,\n',
    '            pack_browser: false,\n'
    '            pregen: false,\n'
    '            bhop: false,\n'
    '            fullbright: false,\n',
    what='extras bhop default',
)
s = sub(
    s,
    '                "pregen" => e.pregen = flag(e.pregen),\n',
    '                "pregen" => e.pregen = flag(e.pregen),\n'
    '                "bhop" => e.bhop = flag(e.bhop),\n',
    what='extras bhop parse',
)
s = sub(
    s,
    '            "packBrowser:{}\\npregen:{}\\nfullbright:{}',
    '            "packBrowser:{}\\npregen:{}\\nbhop:{}\\nfullbright:{}',
    what='extras bhop serialize format',
)
s = sub(
    s,
    '            bool_text(self.pack_browser),\n'
    '            bool_text(self.pregen),\n'
    '            bool_text(self.fullbright),\n',
    '            bool_text(self.pack_browser),\n'
    '            bool_text(self.pregen),\n'
    '            bool_text(self.bhop),\n'
    '            bool_text(self.fullbright),\n',
    what='extras bhop serialize args',
)
s = sub(
    s,
    '    PackBrowser,\n'
    '    Pregen,\n'
    '    /// On the PvP & HUD page (`pvp::rows`).\n',
    '    PackBrowser,\n'
    '    Pregen,\n'
    '    /// Ember Launcher PC: bunny hop (Movement).\n'
    '    Bhop,\n'
    '    /// On the PvP & HUD page (`pvp::rows`).\n',
    what='extras Item::Bhop',
)
s = sub(
    s,
    '        Err("horizon.extras.header.multiplayer"),\n'
    '        Ok(AutoReconnect),\n',
    '        Err("horizon.extras.header.movement"),\n'
    '        Ok(Bhop),\n'
    '        Err("horizon.extras.header.multiplayer"),\n'
    '        Ok(AutoReconnect),\n',
    what='extras rows Bhop',
)
s = sub(
    s,
    '            Item::Pregen => "horizon.extras.pregen",\n',
    '            Item::Pregen => "horizon.extras.pregen",\n'
    '            Item::Bhop => "horizon.extras.bhop",\n',
    what='extras Bhop caption key',
)
s = sub(
    s,
    '            Item::Pregen => "horizon.extras.pregen.tooltip",\n',
    '            Item::Pregen => "horizon.extras.pregen.tooltip",\n'
    '            Item::Bhop => "horizon.extras.bhop.tooltip",\n',
    what='extras Bhop description key',
)
s = sub(
    s,
    '            Item::Pregen => "Chunk pregeneration",\n',
    '            Item::Pregen => "Chunk pregeneration",\n'
    '            Item::Bhop => "Bunny hop",\n',
    what='extras Bhop caption',
)
s = sub(
    s,
    '            | WheelCyclesSettings | MusicPage | PackBrowser | Pregen => {\n',
    '            | WheelCyclesSettings | MusicPage | PackBrowser | Pregen | Bhop => {\n',
    what='extras Bhop parent',
)
s = sub(
    s,
    "    pub fn description(self) -> &'static str {\n"
    '        match self {\n'
    '            Item::Pregen => {\n',
    "    pub fn description(self) -> &'static str {\n"
    '        match self {\n'
    '            Item::Bhop => {\n'
    '                "Hold the jump key to hop again the moment you land and keep the speed of the hop before. Off, jumping is vanilla\'s."\n'
    '            }\n'
    '            Item::Pregen => {\n',
    what='extras Bhop description',
)
s = sub(
    s,
    '            Item::MusicPage => Some(Cost::None),\n',
    '            Item::MusicPage => Some(Cost::None),\n'
    '            Item::Bhop => Some(Cost::None),\n',
    what='extras Bhop cost',
)
s = sub(
    s,
    '            Item::Pregen => e.pregen,\n',
    '            Item::Pregen => e.pregen,\n'
    '            Item::Bhop => e.bhop,\n',
    what='extras Bhop switch',
)
s = sub(
    s,
    '            Item::Pregen => e.pregen = !e.pregen,\n',
    '            Item::Pregen => e.pregen = !e.pregen,\n'
    '            Item::Bhop => e.bhop = !e.bhop,\n',
    what='extras Bhop cycle',
)
write('crates/horizon-client-render/src/extras.rs', s)

# 17. the English and Russian strings of the new entries
s = read('crates/horizon-client/assets/horizon/lang/en_us.json')
s = sub(
    s,
    '  "horizon.mods.browse.done": "%s %s is installed and on.",\n',
    '  "horizon.mods.browse.done": "%s %s is installed and on.",\n'
    '  "horizon.mods.browse.remove": "Remove",\n'
    '  "horizon.mods.browse.removed": "%s is removed from the game folder. Restart the game to unload it.",\n'
    '  "horizon.mods.browse.remove_failed": "Couldn\'t remove it: %s",\n'
    '  "horizon.mods.browse.leave_world": "Leave the world first",\n',
    what='en_us mods remove keys',
)
s = sub(
    s,
    '  "horizon.extras.header.multiplayer": "Multiplayer",\n',
    '  "horizon.extras.header.movement": "Movement",\n'
    '  "horizon.extras.header.multiplayer": "Multiplayer",\n',
    what='en_us movement header',
)
s = sub(
    s,
    '  "horizon.extras.pack_browser": "Resource pack browser",\n',
    '  "horizon.extras.pack_browser": "Resource pack browser",\n'
    '  "horizon.extras.bhop": "Bunny hop",\n'
    '  "horizon.extras.bhop.tooltip": "Hold the jump key to hop again the moment you land and keep the speed of the hop before. Off, jumping is vanilla\'s.",\n',
    what='en_us bhop keys',
)
write('crates/horizon-client/assets/horizon/lang/en_us.json', s)

s = read('crates/horizon-client/assets/horizon/lang/ru_ru.json')
s = sub(
    s,
    '  "horizon.mods.browse.done": "%s %s установлен и включён.",\n',
    '  "horizon.mods.browse.done": "%s %s установлен и включён.",\n'
    '  "horizon.mods.browse.remove": "Удалить",\n'
    '  "horizon.mods.browse.removed": "%s удалён из папки игры. Перезапустите игру, чтобы он выгрузился.",\n'
    '  "horizon.mods.browse.remove_failed": "Не удалось удалить: %s",\n'
    '  "horizon.mods.browse.leave_world": "Сначала выйдите из мира",\n',
    what='ru_ru mods remove keys',
)
s = sub(
    s,
    '  "horizon.extras.header.multiplayer": "Сетевая игра",\n',
    '  "horizon.extras.header.movement": "Движение",\n'
    '  "horizon.extras.header.multiplayer": "Сетевая игра",\n',
    what='ru_ru movement header',
)
s = sub(
    s,
    '  "horizon.extras.pack_browser": "Обзор наборов ресурсов",\n',
    '  "horizon.extras.pack_browser": "Обзор наборов ресурсов",\n'
    '  "horizon.extras.bhop": "Баннихоп",\n'
    '  "horizon.extras.bhop.tooltip": "Держите прыжок, чтобы прыгать снова в момент приземления и сохранять скорость. Выключено — прыжок как в ваниле.",\n',
    what='ru_ru bhop keys',
)
write('crates/horizon-client/assets/horizon/lang/ru_ru.json', s)

# 18. crates/horizon-client-render/src/options_ui.rs: the Mods menu and Remove
s = read('crates/horizon-client-render/src/options_ui.rs')
s = sub(
    s,
    '    /// The open project page\'s Install or Update.\n'
    '    InstallMod,\n',
    '    /// The open project page\'s Install or Update.\n'
    '    InstallMod,\n'
    '    /// The open project page\'s Remove: take an installed mod out of the game.\n'
    '    RemoveMod,\n',
    what='options_ui Act::RemoveMod',
)
s = sub(
    s,
    '    /// Install (or update) the registry\'s content mod with this id.\n'
    '    InstallMod(String),\n',
    '    /// Install (or update) the registry\'s content mod with this id.\n'
    '    InstallMod(String),\n'
    '    /// Remove the registry\'s content mod with this id from the game folder.\n'
    '    RemoveMod(String),\n',
    what='options_ui Event::RemoveMod',
)
s = sub(
    s,
    'fn native_game_page_rows(s: &Settings) -> Vec<Row> {\n'
    '    let mut rows = native_game_rows(s);\n'
    '    if s.mods.installed.is_empty() {\n'
    '        rows.push(Row::Header("horizon.mods.empty"));\n'
    '        return rows;\n'
    '    }\n'
    '    rows.push(Row::Buttons(\n'
    '        button(\n'
    '            0.0,\n'
    '            0.0,\n'
    '            310.0,\n'
    '            tr("starling.mods.details"),\n'
    '            Act::Push(Page::Mods),\n'
    '        ),\n'
    '        None,\n'
    '    ));\n'
    '    let mods = s.mods.installed.iter().enumerate().map(|(i, installed)| {\n',
    'fn native_game_page_rows(s: &Settings) -> Vec<Row> {\n'
    '    let mut rows = native_game_rows(s);\n'
    '    // Ember Launcher PC: the Mods menu in the game: the mod browser (install and remove),\n'
    '    // the resource and shader packs, and the details of the installed mods.\n'
    '    rows.push(Row::Buttons(\n'
    '        button(\n'
    '            0.0,\n'
    '            0.0,\n'
    '            150.0,\n'
    '            tr("horizon.mods.browse"),\n'
    '            Act::Push(Page::ModBrowser),\n'
    '        ),\n'
    '        Some(button(\n'
    '            0.0,\n'
    '            0.0,\n'
    '            150.0,\n'
    '            tr("resourcePack.title"),\n'
    '            Act::Push(Page::Packs),\n'
    '        )),\n'
    '    ));\n'
    '    rows.push(Row::Buttons(\n'
    '        button(\n'
    '            0.0,\n'
    '            0.0,\n'
    '            150.0,\n'
    '            tr("horizon.pages.shader_packs"),\n'
    '            Act::Push(Page::ShaderPacks),\n'
    '        ),\n'
    '        Some(button(\n'
    '            0.0,\n'
    '            0.0,\n'
    '            150.0,\n'
    '            tr("starling.mods.details"),\n'
    '            Act::Push(Page::Mods),\n'
    '        )),\n'
    '    ));\n'
    '    if s.mods.installed.is_empty() {\n'
    '        rows.push(Row::Header("horizon.mods.empty"));\n'
    '        return rows;\n'
    '    }\n'
    '    let mods = s.mods.installed.iter().enumerate().map(|(i, installed)| {\n',
    what='options_ui mods page buttons',
)
s = sub(
    s,
    '        let installing = b.installing.as_deref() == Some(l.id.as_str());\n'
    '        let install = match (&l.installed, installing) {\n'
    '            (_, true) => inactive(button(\n'
    '                0.0,\n'
    '                0.0,\n'
    '                150.0,\n'
    '                tr("horizon.mods.browse.installing"),\n'
    '                Act::None,\n'
    '            )),\n'
    '            (None, false) => button(\n'
    '                0.0,\n'
    '                0.0,\n'
    '                150.0,\n'
    '                tr("horizon.mods.browse.install"),\n'
    '                Act::InstallMod,\n'
    '            ),\n'
    '            (Some(_), false) if l.has_update() => button(\n'
    '                0.0,\n'
    '                0.0,\n'
    '                150.0,\n'
    '                tr("horizon.mods.browse.update"),\n'
    '                Act::InstallMod,\n'
    '            ),\n'
    '            (Some(_), false) => inactive(button(\n'
    '                0.0,\n'
    '                0.0,\n'
    '                150.0,\n'
    '                tr("horizon.mods.browse.installed"),\n'
    '                Act::None,\n'
    '            )),\n'
    '        };\n'
    '        let page = button(\n'
    '            0.0,\n'
    '            0.0,\n'
    '            150.0,\n'
    '            tr("horizon.mods.browse.open_page"),\n'
    '            Act::OpenModPage,\n'
    '        );\n'
    '        rows.push(Row::Buttons(install, Some(page)));\n',
    '        let installing = b.installing.as_deref() == Some(l.id.as_str());\n'
    '        // Ember Launcher PC: while a world is open the mods folder is the world\'s: no install.\n'
    '        let in_world = self.in_world;\n'
    '        let install = match (&l.installed, installing) {\n'
    '            (_, true) => inactive(button(\n'
    '                0.0,\n'
    '                0.0,\n'
    '                150.0,\n'
    '                tr("horizon.mods.browse.installing"),\n'
    '                Act::None,\n'
    '            )),\n'
    '            (None, false) if in_world => inactive(button(\n'
    '                0.0,\n'
    '                0.0,\n'
    '                150.0,\n'
    '                tr("horizon.mods.browse.leave_world"),\n'
    '                Act::None,\n'
    '            )),\n'
    '            (None, false) => button(\n'
    '                0.0,\n'
    '                0.0,\n'
    '                150.0,\n'
    '                tr("horizon.mods.browse.install"),\n'
    '                Act::InstallMod,\n'
    '            ),\n'
    '            (Some(_), false) if in_world => inactive(button(\n'
    '                0.0,\n'
    '                0.0,\n'
    '                150.0,\n'
    '                tr("horizon.mods.browse.installed"),\n'
    '                Act::None,\n'
    '            )),\n'
    '            (Some(_), false) if l.has_update() => button(\n'
    '                0.0,\n'
    '                0.0,\n'
    '                150.0,\n'
    '                tr("horizon.mods.browse.update"),\n'
    '                Act::InstallMod,\n'
    '            ),\n'
    '            (Some(_), false) => inactive(button(\n'
    '                0.0,\n'
    '                0.0,\n'
    '                150.0,\n'
    '                tr("horizon.mods.browse.installed"),\n'
    '                Act::None,\n'
    '            )),\n'
    '        };\n'
    '        let page = button(\n'
    '            0.0,\n'
    '            0.0,\n'
    '            150.0,\n'
    '            tr("horizon.mods.browse.open_page"),\n'
    '            Act::OpenModPage,\n'
    '        );\n'
    '        rows.push(Row::Buttons(install, Some(page)));\n'
    '        if l.installed.is_some() && !installing {\n'
    '            rows.push(Row::Buttons(\n'
    '                button(\n'
    '                    0.0,\n'
    '                    0.0,\n'
    '                    150.0,\n'
    '                    tr("horizon.mods.browse.remove"),\n'
    '                    Act::RemoveMod,\n'
    '                ),\n'
    '                None,\n'
    '            ));\n'
    '        }\n',
    what='options_ui mod project page',
)
arm_old = (
    '                        Act::InstallMod => {\n'
    '                            self.mod_browser.message = None;\n'
    '                            events.push(Event::InstallMod(self.mod_project.clone()));\n'
    '                        }\n'
)
arm_new = (
    '                        Act::InstallMod => {\n'
    '                            self.mod_browser.message = None;\n'
    '                            events.push(Event::InstallMod(self.mod_project.clone()));\n'
    '                        }\n'
    '                        Act::RemoveMod => {\n'
    '                            self.mod_browser.message = None;\n'
    '                            events.push(Event::RemoveMod(self.mod_project.clone()));\n'
    '                        }\n'
)
s = sub(s, arm_old, arm_new, count=2, what='options_ui RemoveMod arms')
write('crates/horizon-client-render/src/options_ui.rs', s)

# 19. crates/horizon-client/src/mod_registry.rs: remove a registry mod from the game folder
s = read('crates/horizon-client/src/mod_registry.rs')
s = sub(
    s,
    '/// Downloads `url` (at most `max` bytes): `https://` only, or a `file://` path\n',
    '/// Removes the registry\'s content mod `id` from `home`: its file in `horizon-mods/` and its\n'
    '/// entry in `mod-browser.json`. The caller turns it off in the game\'s settings; code mods\n'
    '/// stay the launcher\'s. Nothing blocks here for long: it is called on the options screen\'s\n'
    '/// thread, so a removal works while a world is open too.\n'
    'pub fn remove(home: &Path, id: &str) -> Result<(), String> {\n'
    '    let _lock = horizon_mod_package::install_lock::lock_home(home)\n'
    '        .map_err(|e| format!("cannot lock mod browser in {}: {e}", home.display()))?;\n'
    '    let mut list = Installed::load(home)?;\n'
    '    let Some(i) = list.position(id) else {\n'
    '        return Err(format!("{id} was not installed from Horizon\'s registry"));\n'
    '    };\n'
    '    let relative = format!("{}/{id}.hmod", crate::mod_list::DIR);\n'
    '    let file = list.entries[i]["file"].as_str().unwrap_or_default();\n'
    '    if file != relative.as_str() {\n'
    '        return Err("code mods are removed in the launcher".into());\n'
    '    }\n'
    '    let target = home.join(&relative);\n'
    '    if target.exists() {\n'
    '        fs::remove_file(&target).map_err(|e| format!("{}: {e}", target.display()))?;\n'
    '    }\n'
    '    list.entries.remove(i);\n'
    '    list.save(home)\n'
    '}\n'
    '\n'
    '/// Downloads `url` (at most `max` bytes): `https://` only, or a `file://` path\n',
    what='mod_registry remove',
)
write('crates/horizon-client/src/mod_registry.rs', s)

# 20. crates/horizon-client/src/game/interface/options.rs: the Mods menu on H, and Remove
s = read('crates/horizon-client/src/game/interface/options.rs')
s = sub(
    s,
    '    /// While the resource pack screen is open, `resourcepacks/` is looked at once a second\n',
    '    /// Ember Launcher PC: H opens the Mods menu straight over the world. Esc or Done goes back\n'
    '    /// to the game, not to the pause menu.\n'
    '    pub(super) fn open_mods_menu(&mut self) {\n'
    '        self.open_options_at(false, Page::NativeGame);\n'
    '        self.options_from_title = true;\n'
    '    }\n'
    '    /// While the resource pack screen is open, `resourcepacks/` is looked at once a second\n',
    what='options open_mods_menu',
)
s = sub(
    s,
    '                Event::InstallMod(id) => {\n'
    '                    if self.player.is_none() {\n'
    '                        let ui = &mut self.ui.options.mod_browser;\n'
    '                        self.mod_jobs.install(ui, Self::game_dir(), id);\n'
    '                    }\n'
    '                }\n',
    '                Event::InstallMod(id) => {\n'
    '                    if self.player.is_none() {\n'
    '                        let ui = &mut self.ui.options.mod_browser;\n'
    '                        self.mod_jobs.install(ui, Self::game_dir(), id);\n'
    '                    }\n'
    '                }\n'
    '                // Ember Launcher PC: remove an installed mod from the game. The file goes now;\n'
    '                // a world that already loaded the mod keeps it until the game starts again.\n'
    '                Event::RemoveMod(id) => {\n'
    '                    let home = Self::game_dir();\n'
    '                    let name = self\n'
    '                        .ui\n'
    '                        .options\n'
    '                        .mod_browser\n'
    '                        .listing(&id)\n'
    '                        .map_or_else(|| id.clone(), |l| l.name.clone());\n'
    '                    match horizon_client::mod_registry::remove(&home, &id) {\n'
    '                        Ok(()) => {\n'
    '                            self.settings.mods.enabled.remove(&id);\n'
    '                            self.settings.mods.disabled.remove(&id);\n'
    '                            self.settings.save(&Self::options_path());\n'
    '                            for listing in &mut self.ui.options.mod_browser.listings {\n'
    '                                if listing.id == id {\n'
    '                                    listing.installed = None;\n'
    '                                }\n'
    '                            }\n'
    '                            if self.player.is_none() {\n'
    '                                self.start_mods();\n'
    '                            }\n'
    '                            self.switch_mods(false);\n'
    '                            self.ui.options.mod_browser.message = Some((\n'
    '                                lang::tr("horizon.mods.browse.removed", &[&name]),\n'
    '                                true,\n'
    '                            ));\n'
    '                        }\n'
    '                        Err(why) => {\n'
    '                            log::warn!("Horizon: the mod {id} was not removed: {why}");\n'
    '                            self.ui.options.mod_browser.message = Some((\n'
    '                                lang::tr("horizon.mods.browse.remove_failed", &[&why]),\n'
    '                                false,\n'
    '                            ));\n'
    '                        }\n'
    '                    }\n'
    '                    self.ui.options.layout_changed();\n'
    '                }\n',
    what='options Event::RemoveMod',
)
write('crates/horizon-client/src/game/interface/options.rs', s)

# 21. crates/horizon-client/src/game/interface/startup_menu.rs: Remove on the startup menu too
s = read('crates/horizon-client/src/game/interface/startup_menu.rs')
s = sub(
    s,
    '                Event::InstallMod(id) => {\n'
    '                    let ui = &mut self.menu.options.mod_browser;\n'
    '                    self.menu.mod_jobs.install(ui, Game::game_dir(), id);\n'
    '                }\n',
    '                Event::InstallMod(id) => {\n'
    '                    let ui = &mut self.menu.options.mod_browser;\n'
    '                    self.menu.mod_jobs.install(ui, Game::game_dir(), id);\n'
    '                }\n'
    '                // Ember Launcher PC: take an installed mod out of the game folder.\n'
    '                Event::RemoveMod(id) => {\n'
    '                    let home = Game::game_dir();\n'
    '                    let name = self\n'
    '                        .menu\n'
    '                        .options\n'
    '                        .mod_browser\n'
    '                        .listing(&id)\n'
    '                        .map_or_else(|| id.clone(), |l| l.name.clone());\n'
    '                    match horizon_client::mod_registry::remove(&home, &id) {\n'
    '                        Ok(()) => {\n'
    '                            self.settings.mods.enabled.remove(&id);\n'
    '                            self.settings.mods.disabled.remove(&id);\n'
    '                            self.save_menu_settings();\n'
    '                            for listing in &mut self.menu.options.mod_browser.listings {\n'
    '                                if listing.id == id {\n'
    '                                    listing.installed = None;\n'
    '                                }\n'
    '                            }\n'
    '                            self.menu.options.mod_browser.message = Some((\n'
    '                                horizon_client::lang::tr("horizon.mods.browse.removed", &[&name]),\n'
    '                                true,\n'
    '                            ));\n'
    '                        }\n'
    '                        Err(why) => {\n'
    '                            self.menu.options.mod_browser.message = Some((\n'
    '                                horizon_client::lang::tr(\n'
    '                                    "horizon.mods.browse.remove_failed",\n'
    '                                    &[&why],\n'
    '                                ),\n'
    '                                false,\n'
    '                            ));\n'
    '                        }\n'
    '                    }\n'
    '                    self.menu.options.layout_changed();\n'
    '                }\n',
    what='startup_menu Event::RemoveMod',
)
write('crates/horizon-client/src/game/interface/startup_menu.rs', s)

# 22. crates/horizon-client/src/game/interface/play_keys.rs: H opens the Mods menu in a world
s = read('crates/horizon-client/src/game/interface/play_keys.rs')
s = sub(
    s,
    '        if self.remote.is_some() && self.remote_key(key)? {\n'
    '            return Ok(());\n'
    '        }\n'
    '        match key {\n',
    '        if self.remote.is_some() && self.remote_key(key)? {\n'
    '            return Ok(());\n'
    '        }\n'
    '        // Ember Launcher PC: H opens the Mods menu over the world; Esc or Done returns to it.\n'
    '        if key == KeyCode::KeyH && self.screen == Screen::Playing && self.title.is_none() {\n'
    '            self.open_mods_menu();\n'
    '            return Ok(());\n'
    '        }\n'
    '        match key {\n',
    what='play_keys H opens mods',
)
write('crates/horizon-client/src/game/interface/play_keys.rs', s)
print('mods menu and bhop patched')
