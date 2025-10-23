use super::components::GameState;
use bevy::prelude::*;

pub struct ChatGamePlugin;

impl Plugin for ChatGamePlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(OnEnter(GameState::ChatGame), setup_chat_game)
            .add_systems(
                Update,
                chat_game_action.run_if(in_state(GameState::ChatGame)),
            )
            .add_systems(OnExit(GameState::ChatGame), cleanup_chat_game);
    }
}

fn setup_chat_game(mut commands: Commands) {}

fn chat_game_action() {}

fn cleanup_chat_game() {}
