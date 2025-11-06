use crate::assets::Assets;
use crate::components::LastGameState;

use super::components::GameState;
use bevy::prelude::*;
use serde::Deserialize;

pub struct SortGamePlugin;

impl Plugin for SortGamePlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(OnEnter(GameState::SortGame), setup_sort_game)
            .add_systems(
                Update,
                (update_dragging_pos, drag_sentence, check_drop)
                    .run_if(in_state(GameState::SortGame)),
            )
            .add_systems(OnExit(GameState::SortGame), cleanup_sort_game);
    }
}

#[derive(Resource)]
struct SentenceCount {
    count: usize,
}

#[derive(Component)]
struct SortGameEntity;

#[derive(Component)]
struct Dragging {
    offset: Vec2,
    original_entity: Entity,
}

#[derive(Component)]
struct DragGhost;

#[derive(Component)]
struct Sentence {
    text: String,
    is_good: bool,
}

#[derive(Component)]
struct DropZone {
    is_good: bool,
}

#[derive(Component)]
struct SentenceContainer;

#[derive(Deserialize)]
struct SentencesConfig {
    sentences: Vec<SentenceEntry>,
}

#[derive(Deserialize)]
struct SentenceEntry {
    text: String,
    is_good: bool,
}

fn get_sentences() -> Vec<(String, bool)> {
    match Assets::get("sentences.toml") {
        Some(file) => {
            let content = std::str::from_utf8(file.data.as_ref())
                .expect("Failed to read sentences.toml as UTF-8");

            let config: SentencesConfig =
                toml::from_str(content).expect("Failed to parse sentences.toml");

            config
                .sentences
                .into_iter()
                .map(|s| (s.text, s.is_good))
                .collect()
        }
        None => {
            error!("sentences.toml not found in assets");
            vec![
                ("Default good sentence".to_string(), true),
                ("Default bad sentence".to_string(), false),
            ]
        }
    }
}

const GOOD_ZONE: Color = Color::srgba(0.2, 0.7, 0.3, 0.3);
const BAD_ZONE: Color = Color::srgba(0.7, 0.2, 0.2, 0.3);
const NORMAL_SENTENCE: Color = Color::srgba(0.2, 0.2, 0.2, 0.2);
const DRAGGING_SENTENCE: Color = Color::srgba(0.5, 0.5, 0.5, 0.5);

fn setup_sort_game(mut commands: Commands) {
    let sentences = get_sentences();

    commands.insert_resource(SentenceCount {
        count: sentences.len(),
    });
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
            spawn_drop_zone(parent, "Good Practices", true, GOOD_ZONE);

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
                            for (text, is_good) in sentences.iter() {
                                spawn_sentence(parent, text.clone(), *is_good);
                            }
                        });
                });

            spawn_drop_zone(parent, "Bad Practices", false, BAD_ZONE);
        });
}

fn check_drop(
    mut commands: Commands,
    drop_zone_query: Query<(Entity, &Interaction, &DropZone)>,
    mut ghost_query: Query<(Entity, &Dragging, &Sentence, &mut Node), With<DragGhost>>,
    mouse_button: Res<ButtonInput<MouseButton>>,
    mut visibility_query: Query<&mut Visibility>,
    mut sentence_count: ResMut<SentenceCount>,
    mut next_state: ResMut<NextState<GameState>>,
) {
    if mouse_button.just_released(MouseButton::Left) {
        for (ghost_entity, dragging, sentence, mut node) in &mut ghost_query {
            for (zone_entity, interaction, drop_zone) in &drop_zone_query {
                if *interaction == Interaction::Hovered {
                    if sentence.is_good == drop_zone.is_good {
                        node.position_type = PositionType::Relative;
                        node.left = Val::Auto;
                        node.top = Val::Auto;
                        node.width = Val::Percent(90.0);

                        commands.entity(ghost_entity).remove::<Dragging>();
                        commands.entity(ghost_entity).remove::<DragGhost>();
                        commands
                            .entity(ghost_entity)
                            .set_parent_in_place(zone_entity);
                        commands.entity(dragging.original_entity).despawn();

                        sentence_count.count -= 1;
                        if sentence_count.count == 0 {
                            next_state.set(GameState::WinScreen);
                        }

                        return;
                    }
                }
            }
        }
        for (ghost_entity, dragging, _sentence, _node) in &ghost_query {
            if let Ok(mut visibility) = visibility_query.get_mut(dragging.original_entity) {
                *visibility = Visibility::Visible;
            }
            commands.entity(ghost_entity).despawn();
        }
    }
}

fn drag_sentence(
    mut commands: Commands,
    mut sentence_query: Query<
        (
            Entity,
            &UiGlobalTransform,
            &ComputedNode,
            &Interaction,
            &Sentence,
        ),
        (Changed<Interaction>, With<Sentence>, Without<DragGhost>),
    >,
    mut visibility_query: Query<&mut Visibility>,
    window: Single<&Window>,
    container_query: Query<Entity, With<SortGameEntity>>,
) {
    for (entity, ui_transform, computed_node, interaction, sentence) in &mut sentence_query {
        if *interaction == Interaction::Pressed {
            if let Some(cursor_pos) = window.cursor_position() {
                if let Ok(mut visibility) = visibility_query.get_mut(entity) {
                    *visibility = Visibility::Hidden;
                }

                let scale_factor = computed_node.inverse_scale_factor();
                let sentence_center = ui_transform.translation * scale_factor;
                let size_logical = computed_node.size() * scale_factor;

                let offset = sentence_center - cursor_pos;

                if let Ok(root_entity) = container_query.single() {
                    commands.entity(root_entity).with_children(|parent| {
                        parent
                            .spawn((
                                Node {
                                    position_type: PositionType::Absolute,
                                    width: Val::Px(size_logical.x),
                                    min_height: Val::Px(size_logical.y),
                                    justify_content: JustifyContent::Center,
                                    align_items: AlignItems::Center,
                                    padding: UiRect::all(Val::Px(15.0)),
                                    left: Val::Px(sentence_center.x - size_logical.x / 2.0),
                                    top: Val::Px(sentence_center.y - size_logical.y / 2.0),
                                    ..default()
                                },
                                BackgroundColor(DRAGGING_SENTENCE),
                                DragGhost,
                                Dragging {
                                    offset,
                                    original_entity: entity,
                                },
                                Sentence {
                                    text: sentence.text.clone(),
                                    is_good: sentence.is_good,
                                },
                            ))
                            .with_children(|parent| {
                                parent.spawn((
                                    Text::new(sentence.text.clone()),
                                    TextFont {
                                        font_size: 18.0,
                                        ..default()
                                    },
                                    TextColor(Color::WHITE),
                                    TextLayout::new_with_justify(Justify::Center),
                                ));
                            });
                    });
                }
            }
        }
    }
}

fn update_dragging_pos(
    mut dragging_query: Query<(&mut Node, &Dragging), With<DragGhost>>,
    window: Single<&Window>,
) {
    let Some(cursor_pos) = window.cursor_position() else {
        return;
    };

    for (mut node, dragging) in &mut dragging_query {
        let target_center = cursor_pos + dragging.offset;

        let width = if let Val::Px(w) = node.width {
            w
        } else {
            200.0
        };

        let height = if let Val::Px(h) = node.min_height {
            h
        } else {
            60.0
        };

        node.left = Val::Px(target_center.x - width / 2.0);
        node.top = Val::Px(target_center.y - height / 2.0);
    }
}

fn spawn_drop_zone(
    parent: &mut bevy::ecs::relationship::RelatedSpawnerCommands<ChildOf>,
    title: &str,
    is_good: bool,
    color: Color,
) {
    parent
        .spawn((
            Button,
            Node {
                width: Val::Percent(28.0),
                height: Val::Percent(100.0),
                flex_direction: FlexDirection::Column,
                align_items: AlignItems::Center,
                padding: UiRect::all(Val::Px(15.0)),
                border: UiRect::all(Val::Px(3.0)),
                row_gap: Val::Px(10.0),
                ..default()
            },
            BackgroundColor(color),
            BorderColor::all(Color::WHITE),
            DropZone { is_good },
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

fn cleanup_sort_game(
    mut commands: Commands,
    sort_game_query: Query<Entity, With<SortGameEntity>>,
    mut last_game_state: ResMut<LastGameState>,
) {
    last_game_state.game_state = GameState::SortGame;
    for entity in &sort_game_query {
        commands.entity(entity).despawn();
    }
}
