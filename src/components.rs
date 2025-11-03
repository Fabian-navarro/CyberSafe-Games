use bevy::prelude::*;

#[derive(States, Debug, Clone, Copy, PartialEq, Eq, Hash, Default)]
pub enum GameState {
    #[default]
    Menu,
    ChatGame,
    ConnectionsGame,
    SortGame,
    WinScreen,
}

#[derive(Resource)]
pub struct LastGameState {
    pub game_state: GameState,
}
