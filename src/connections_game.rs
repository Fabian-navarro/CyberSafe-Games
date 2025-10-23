use super::components::GameState;
use bevy::prelude::*;

pub struct ConnectionsGamePlugin;

impl Plugin for ConnectionsGamePlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(OnEnter(GameState::ConnectionsGame), setup_connections_game)
            .add_systems(
                Update,
                connections_game_action.run_if(in_state(GameState::ConnectionsGame)),
            )
            .add_systems(OnExit(GameState::ConnectionsGame), cleanup_connections_game);
    }
}

fn setup_connections_game(mut commands: Commands) {}

fn connections_game_action() {}

fn cleanup_connections_game() {}
