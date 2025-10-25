use super::components::GameState;
use bevy::{prelude::*, transform};

pub struct SortGamePlugin;

impl Plugin for SortGamePlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(OnEnter(GameState::SortGame), setup_sort_game)
            .add_systems(
                Update,
                (update_dragging_pos, drag_sentence, sort_game_update)
                    .run_if(in_state(GameState::SortGame)),
            )
            .add_systems(OnExit(GameState::SortGame), cleanup_sort_game);
    }
}

fn sort_game_update(window: Single<&Window>, mouse_button: Res<ButtonInput<MouseButton>>) {
    if mouse_button.just_pressed(MouseButton::Left) {
        if let Some(cursor_pos) = window.cursor_position() {
            println!("{}", cursor_pos);
        }
    }
}

#[derive(Component)]
struct SortGameEntity;

#[derive(Component)]
struct Dragging {
    offset: Vec2,
    original_entity: Entity, // Reference to the original button
}

#[derive(Component)]
struct DragGhost; // Marker for the dragged copy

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
const DRAGGING_SENTENCE: Color = Color::srgba(0.5, 0.5, 0.5, 0.5);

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
    // Query to detect when dragging stops
    ghost_query: Query<(Entity, &Dragging), With<DragGhost>>,
    mouse_button: Res<ButtonInput<MouseButton>>,
) {
    // First, handle stopping drag (mouse released)
    if mouse_button.just_released(MouseButton::Left) {
        for (ghost_entity, dragging) in &ghost_query {
            // Make original visible again
            if let Ok(mut visibility) = visibility_query.get_mut(dragging.original_entity) {
                *visibility = Visibility::Visible;
            }
            // Despawn the ghost
            commands.entity(ghost_entity).despawn();
        }
    }

    // Handle starting drag
    for (entity, ui_transform, computed_node, interaction, sentence) in &mut sentence_query {
        if *interaction == Interaction::Pressed {
            if let Some(cursor_pos) = window.cursor_position() {
                // Hide the original button
                if let Ok(mut visibility) = visibility_query.get_mut(entity) {
                    *visibility = Visibility::Hidden;
                }

                // Convert UI transform to logical coordinates (cursor space)
                let scale_factor = computed_node.inverse_scale_factor();
                let sentence_center = ui_transform.translation * scale_factor;
                let size_logical = computed_node.size() * scale_factor;

                let offset = sentence_center - cursor_pos;

                // Get the root entity to attach the ghost to
                if let Ok(root_entity) = container_query.single() {
                    // Spawn a ghost button at the same position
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
        // Calculate the target center position
        let target_center = cursor_pos + dragging.offset;

        // Get width from the node
        let width = if let Val::Px(w) = node.width {
            w
        } else {
            200.0 // fallback
        };

        let height = if let Val::Px(h) = node.min_height {
            h
        } else {
            60.0 // fallback
        };

        // Update position
        node.left = Val::Px(target_center.x - width / 2.0);
        node.top = Val::Px(target_center.y - height / 2.0);
    }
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
