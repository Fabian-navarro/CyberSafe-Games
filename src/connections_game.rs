use super::components::{GameState, LastGameState};
use bevy::prelude::*;
use rand::seq::SliceRandom;

pub struct ConnectionsGamePlugin;

impl Plugin for ConnectionsGamePlugin {
    fn build(&self, app: &mut App) {
        app.init_resource::<ConnectionsGameData>()
            .add_systems(OnEnter(GameState::ConnectionsGame), setup_connections_game)
            .add_systems(
                Update,
                (
                    handle_button_interaction,
                    update_button_colors,
                    check_for_match,
                )
                    .run_if(in_state(GameState::ConnectionsGame)),
            )
            .add_systems(OnExit(GameState::ConnectionsGame), cleanup_connections_game);
    }
}

#[derive(Clone)]
struct Item {
    text: String,
    category: usize,
}

#[derive(Component)]
struct ItemButton {
    index: usize,
}

#[derive(Component)]
struct ConnectionsUI;

#[derive(Component)]
struct CategoryGroup;

#[derive(Component)]
struct GridContainer;

#[derive(Resource)]
struct ConnectionsGameData {
    items: Vec<Item>,
    selected: Vec<usize>,
    matched_categories: Vec<usize>,
    button_entities: Vec<Entity>,
    matched_groups_container: Option<Entity>,
    grid_container: Option<Entity>,
}

impl Default for ConnectionsGameData {
    fn default() -> Self {
        let mut items = get_game_items();
        let mut rng = rand::rng();
        items.shuffle(&mut rng);

        Self {
            items,
            selected: Vec::new(),
            matched_categories: Vec::new(),
            button_entities: Vec::new(),
            matched_groups_container: None,
            grid_container: None,
        }
    }
}

fn get_game_items() -> Vec<Item> {
    vec![
        Item {
            text: "APPLE".to_string(),
            category: 0,
        },
        Item {
            text: "BANANA".to_string(),
            category: 0,
        },
        Item {
            text: "ORANGE".to_string(),
            category: 0,
        },
        Item {
            text: "RED".to_string(),
            category: 1,
        },
        Item {
            text: "BLUE".to_string(),
            category: 1,
        },
        Item {
            text: "GREEN".to_string(),
            category: 1,
        },
        Item {
            text: "DOG".to_string(),
            category: 2,
        },
        Item {
            text: "CAT".to_string(),
            category: 2,
        },
        Item {
            text: "BIRD".to_string(),
            category: 2,
        },
    ]
}

fn get_category_name(category: usize) -> &'static str {
    match category {
        0 => "FRUITS",
        1 => "COLORS",
        2 => "ANIMALS",
        _ => "UNKNOWN",
    }
}

fn get_category_color(category: usize) -> Color {
    match category {
        0 => Color::srgb(0.2, 0.6, 0.3),
        1 => Color::srgb(0.3, 0.4, 0.8),
        2 => Color::srgb(0.8, 0.5, 0.2),
        _ => Color::srgb(0.5, 0.5, 0.5),
    }
}

fn setup_connections_game(mut commands: Commands, mut game_data: ResMut<ConnectionsGameData>) {
    *game_data = ConnectionsGameData::default();

    let root = commands
        .spawn((
            Node {
                width: Val::Percent(100.0),
                height: Val::Percent(100.0),
                justify_content: JustifyContent::Center,
                align_items: AlignItems::Center,
                flex_direction: FlexDirection::Column,
                ..default()
            },
            BackgroundColor(Color::srgb(0.1, 0.1, 0.15)),
            ConnectionsUI,
        ))
        .id();

    let container = commands
        .spawn((
            Node {
                flex_direction: FlexDirection::Column,
                row_gap: Val::Px(10.0),
                ..default()
            },
            ConnectionsUI,
        ))
        .id();

    commands.entity(root).add_children(&[container]);

    // Container for matched groups (at the top)
    let matched_groups = commands
        .spawn((
            Node {
                flex_direction: FlexDirection::Column,
                row_gap: Val::Px(10.0),
                ..default()
            },
            ConnectionsUI,
        ))
        .id();

    game_data.matched_groups_container = Some(matched_groups);
    commands.entity(container).add_children(&[matched_groups]);

    let grid = commands
        .spawn((
            Node {
                display: Display::Grid,
                grid_template_columns: vec![
                    GridTrack::px(180.0),
                    GridTrack::px(180.0),
                    GridTrack::px(180.0),
                ],
                grid_template_rows: vec![
                    GridTrack::px(120.0),
                    GridTrack::px(120.0),
                    GridTrack::px(120.0),
                ],
                column_gap: Val::Px(10.0),
                row_gap: Val::Px(10.0),
                ..default()
            },
            GridContainer,
            ConnectionsUI,
        ))
        .id();

    game_data.grid_container = Some(grid);
    commands.entity(container).add_children(&[grid]);

    let items_clone = game_data.items.clone();

    let buttons: Vec<Entity> = items_clone
        .iter()
        .enumerate()
        .map(|(index, item)| {
            let button = commands
                .spawn((
                    Button,
                    Node {
                        width: Val::Percent(100.0),
                        height: Val::Percent(100.0),
                        justify_content: JustifyContent::Center,
                        align_items: AlignItems::Center,
                        ..default()
                    },
                    BackgroundColor(Color::srgb(0.3, 0.3, 0.35)),
                    ItemButton { index },
                    ConnectionsUI,
                ))
                .with_children(|parent| {
                    parent.spawn((
                        Text::new(item.text.clone()),
                        TextFont {
                            font_size: 20.0,
                            ..default()
                        },
                        TextColor(Color::WHITE),
                    ));
                })
                .id();

            commands.entity(grid).add_children(&[button]);
            button
        })
        .collect();

    game_data.button_entities = buttons;
}

fn handle_button_interaction(
    mut interaction_query: Query<(&Interaction, &ItemButton), Changed<Interaction>>,
    mut game_data: ResMut<ConnectionsGameData>,
) {
    for (interaction, item_button) in interaction_query.iter_mut() {
        if *interaction == Interaction::Pressed {
            let index = item_button.index;

            let item_category = game_data.items[index].category;
            if game_data.matched_categories.contains(&item_category) {
                continue;
            }

            if let Some(pos) = game_data.selected.iter().position(|&i| i == index) {
                game_data.selected.remove(pos);
            } else if game_data.selected.len() < 3 {
                game_data.selected.push(index);
            }
        }
    }
}

fn update_button_colors(
    mut button_query: Query<(&ItemButton, &mut BackgroundColor)>,
    game_data: Res<ConnectionsGameData>,
) {
    for (item_button, mut bg_color) in button_query.iter_mut() {
        let index = item_button.index;

        if game_data.selected.contains(&index) {
            *bg_color = BackgroundColor(Color::srgb(0.5, 0.5, 0.2));
        } else {
            *bg_color = BackgroundColor(Color::srgb(0.3, 0.3, 0.35));
        }
    }
}

fn check_for_match(
    mut game_data: ResMut<ConnectionsGameData>,
    mut commands: Commands,
    mut next_state: ResMut<NextState<GameState>>,
) {
    if game_data.selected.len() != 3 {
        return;
    }

    let categories: Vec<usize> = game_data
        .selected
        .iter()
        .map(|&idx| game_data.items[idx].category)
        .collect();

    if categories[0] == categories[1] && categories[1] == categories[2] {
        let matched_category = categories[0];

        if !game_data.matched_categories.contains(&matched_category) {
            game_data.matched_categories.push(matched_category);

            let matched_items: Vec<String> = game_data
                .selected
                .iter()
                .map(|&idx| game_data.items[idx].text.clone())
                .collect();

            for &selected_idx in &game_data.selected {
                if let Some(button_entity) = game_data.button_entities.get(selected_idx) {
                    commands.entity(*button_entity).despawn();
                }
            }

            if let Some(matched_container) = game_data.matched_groups_container {
                commands.entity(matched_container).with_children(|parent| {
                    parent
                        .spawn((
                            Node {
                                width: Val::Px(560.0),
                                height: Val::Px(120.0),
                                justify_content: JustifyContent::Center,
                                align_items: AlignItems::Center,
                                flex_direction: FlexDirection::Column,
                                padding: UiRect::all(Val::Px(15.0)),
                                ..default()
                            },
                            BackgroundColor(get_category_color(matched_category)),
                            CategoryGroup,
                            ConnectionsUI,
                        ))
                        .with_children(|parent| {
                            parent.spawn((
                                Text::new(get_category_name(matched_category)),
                                TextFont {
                                    font_size: 18.0,
                                    ..default()
                                },
                                TextColor(Color::WHITE),
                                Node {
                                    margin: UiRect::bottom(Val::Px(8.0)),
                                    ..default()
                                },
                            ));

                            parent.spawn((
                                Text::new(matched_items.join(", ")),
                                TextFont {
                                    font_size: 22.0,
                                    ..default()
                                },
                                TextColor(Color::WHITE),
                            ));
                        });
                });
            }

            if game_data.matched_categories.len() == 3 {
                next_state.set(GameState::WinScreen);
            }
        }

        game_data.selected.clear();
    }
}

fn cleanup_connections_game(
    mut commands: Commands,
    query: Query<Entity, With<ConnectionsUI>>,
    mut last_game_state: ResMut<LastGameState>,
) {
    last_game_state.game_state = GameState::ConnectionsGame;
    for entity in query.iter() {
        commands.entity(entity).despawn();
    }
}
