use ::bevy::prelude::*;

mod components;

use components::*;

fn main() {
    App::new()
        .add_plugins(DefaultPlugins)
        .init_state::<GameState>()
        .run();
}
