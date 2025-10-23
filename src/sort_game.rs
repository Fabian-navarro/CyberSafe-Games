use super::components::GameState;
use bevy::prelude::*;

pub struct SortGamePlugin;

impl Plugin for SortGamePlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(OnEnter(GameState::SortGame), setup_sort_game)
            .add_systems(
                Update,
                sort_game_update.run_if(in_state(GameState::SortGame)),
            )
            .add_systems(OnExit(GameState::SortGame), cleanup_sort_game);
    }
}

fn sort_game_update() {
    //TODO: Drag for sentences, check when dragged to correct spot and snap back or to correct box
}

#[derive(Component)]
struct SortGameEntity;

#[derive(Component)]
struct Sentence {
    text: String,
    is_good: bool,
    original_position: Vec2,
}

#[derive(Component)]
struct DropZone {
    zone_type: ZoneType,
}

#[derive(Component, PartialEq)]
enum ZoneType {
    Good,
    Bad,
}

#[derive(Component)]
struct SentenceContainer;

fn get_sentences() -> Vec<(String, bool)> {
    //TODO: Read from File
    vec![
        ("good".to_string(), true),
        ("bad".to_string(), false),
        ("bad".to_string(), false),
        ("good".to_string(), true),
        ("bad".to_string(), false),
    ]
}

const GOOD_ZONE: Color = Color::srgba(0.2, 0.7, 0.3, 0.3);
const BAD_ZONE: Color = Color::srgba(0.7, 0.2, 0.2, 0.3);
const NORMAL_SENTENCE: Color = Color::srgba(0.2, 0.2, 0.2, 0.2);

fn setup_sort_game(mut commands: Commands) {
    let sentences = get_sentences();

    commands
        .spawn((
            Node {
                width: Val::Percent(100.0),
                height: Val::Percent(100.0),
                flex_direction: FlexDirection::Row,
                justify_content: JustifyContent::SpaceBetween,
                padding: UiRect::all(Val::Px(20.0)),
                ..default()
            },
            BackgroundColor(Color::srgb(0.1, 0.1, 0.1)),
            SortGameEntity,
        ))
        .with_children(|parent| {
            spawn_drop_zone(parent, "Good Practices", ZoneType::Good, GOOD_ZONE);

            parent
                .spawn((Node {
                    width: Val::Percent(40.0),
                    height: Val::Percent(100.0),
                    flex_direction: FlexDirection::Column,
                    align_items: AlignItems::Center,
                    padding: UiRect::all(Val::Px(20.0)),
                    ..default()
                },))
                .with_children(|parent| {
                    parent.spawn((
                        Text::new("Sort the Sentences"),
                        TextFont {
                            font_size: 40.0,
                            ..default()
                        },
                        TextColor(Color::WHITE),
                        Node {
                            margin: UiRect::bottom(Val::Px(30.0)),
                            ..default()
                        },
                    ));

                    parent
                        .spawn((
                            Node {
                                width: Val::Percent(100.0),
                                flex_direction: FlexDirection::Column,
                                align_items: AlignItems::Center,
                                row_gap: Val::Px(10.0),
                                ..default()
                            },
                            SentenceContainer,
                        ))
                        .with_children(|parent| {
                            for (idx, (text, is_good)) in sentences.iter().enumerate() {
                                spawn_sentence(parent, text.clone(), *is_good, idx);
                            }
                        });
                });

            spawn_drop_zone(parent, "Bad Practices", ZoneType::Bad, BAD_ZONE);
        });
}

fn spawn_drop_zone(
    parent: &mut bevy::ecs::relationship::RelatedSpawnerCommands<ChildOf>,
    title: &str,
    zone_type: ZoneType,
    color: Color,
) {
    parent
        .spawn((
            Node {
                width: Val::Percent(28.0),
                height: Val::Percent(100.0),
                flex_direction: FlexDirection::Column,
                align_items: AlignItems::Center,
                padding: UiRect::all(Val::Px(15.0)),
                border: UiRect::all(Val::Px(3.0)),
                ..default()
            },
            BackgroundColor(color),
            BorderColor::all(Color::WHITE),
            DropZone { zone_type },
        ))
        .with_children(|parent| {
            parent.spawn((
                Text::new(title),
                TextFont {
                    font_size: 30.0,
                    ..default()
                },
                TextColor(Color::WHITE),
                Node {
                    margin: UiRect::bottom(Val::Px(20.0)),
                    ..default()
                },
            ));
        });
}

fn spawn_sentence(
    parent: &mut bevy::ecs::relationship::RelatedSpawnerCommands<ChildOf>,
    text: String,
    is_good: bool,
    idx: usize,
) {
    parent
        .spawn((
            Button,
            Node {
                width: Val::Percent(90.0),
                min_height: Val::Px(60.0),
                justify_content: JustifyContent::Center,
                align_items: AlignItems::Center,
                padding: UiRect::all(Val::Px(15.0)),
                ..default()
            },
            BackgroundColor(NORMAL_SENTENCE),
            Sentence {
                text: text.clone(),
                is_good,
                original_position: Vec2::new(0.0, idx as f32 * 70.0),
            },
        ))
        .with_children(|parent| {
            parent.spawn((
                Text::new(text),
                TextFont {
                    font_size: 18.0,
                    ..default()
                },
                TextColor(Color::WHITE),
                TextLayout::new_with_justify(Justify::Center),
            ));
        });
}

fn cleanup_sort_game(mut commands: Commands, sort_game_query: Query<Entity, With<SortGameEntity>>) {
    for entity in &sort_game_query {
        commands.entity(entity).despawn();
    }
}
