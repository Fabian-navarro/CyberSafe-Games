use ::bevy::prelude::*;
mod chat_game;
mod components;
mod connections_game;
mod menu;
mod sort_game;
use chat_game::ChatGamePlugin;
use components::*;
use menu::MenuPlugin;
use sort_game::SortGamePlugin;

use connections_game::ConnectionsGamePlugin;

fn main() {
    App::new()
        .add_plugins(DefaultPlugins)
        .init_state::<GameState>()
        .add_systems(Startup, setup_camera)
        .add_plugins(MenuPlugin)
        .add_plugins(SortGamePlugin)
        .add_plugins(ChatGamePlugin)
        .add_plugins(ConnectionsGamePlugin)
        .run();
}

fn setup_camera(mut commands: Commands) {
    commands.spawn(Camera2d);
}
