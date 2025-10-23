use super::components::GameState;
use bevy::prelude::*;

pub struct SortGamePlugin;

impl Plugin for SortGamePlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(OnEnter(GameState::SortGame), setup_sort_game)
            .add_systems(
                Update,
                sort_game_action.run_if(in_state(GameState::SortGame)),
            )
            .add_systems(OnExit(GameState::SortGame), cleanup_sort_game);
    }
}

#[derive(Component)]
struct SortGameEntity;

pub fn setup_sort_game(mut commands: Commands) {
    commands
        .spawn((
            Node {
                width: Val::Percent(100.0),
                height: Val::Percent(100.0),
                align_items: AlignItems::Center,
                justify_content: JustifyContent::Center,
                flex_direction: FlexDirection::Column,
                ..default()
            },
            SortGameEntity,
        ))
        .with_children(|parent| {
            parent.spawn((
                Text::new("Sort Game"),
                TextFont {
                    font_size: 60.0,
                    ..default()
                },
                TextColor(Color::WHITE),
                Node {
                    margin: UiRect::all(Val::Px(50.0)),
                    ..default()
                },
            ));
        });
}

pub fn sort_game_action() {}

pub fn cleanup_sort_game(
    mut commands: Commands,
    sort_game_query: Query<Entity, With<SortGameEntity>>,
) {
    for entity in &sort_game_query {
        commands.entity(entity).despawn();
    }
}
