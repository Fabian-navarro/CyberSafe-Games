use super::components::{GameState, LastGameState};
use crate::assets::Assets;
use bevy::prelude::*;
use rand::seq::SliceRandom;
use serde::Deserialize;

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
    category_names: Vec<String>,
    category_colors: Vec<Color>,
}

impl Default for ConnectionsGameData {
    fn default() -> Self {
        let (items, category_names, category_colors) = get_game_items();
        let mut rng = rand::rng();
        let mut items = items;
        items.shuffle(&mut rng);

        Self {
            items,
            selected: Vec::new(),
            matched_categories: Vec::new(),
            button_entities: Vec::new(),
            matched_groups_container: None,
            grid_container: None,
            category_names,
            category_colors,
        }
    }
}

#[derive(Deserialize)]
struct ConnectionsConfig {
    categories: Vec<CategoryEntry>,
}

#[derive(Deserialize)]
struct CategoryEntry {
    name: String,
    #[serde(default)]
    color: Option<[f32; 3]>,
    items: Vec<String>,
}

const DEFAULT_COLORS: [[f32; 3]; 10] = [
    [0.2, 0.6, 0.3], // Green
    [0.3, 0.4, 0.8], // Blue
    [0.8, 0.5, 0.2], // Orange
    [0.7, 0.3, 0.5], // Pink
    [0.5, 0.2, 0.7], // Purple
    [0.4, 0.7, 0.3], // Lime
    [0.7, 0.6, 0.2], // Yellow
    [0.3, 0.6, 0.6], // Teal
    [0.8, 0.3, 0.3], // Red
    [0.5, 0.5, 0.7], // Lavender
];

fn get_game_items() -> (Vec<Item>, Vec<String>, Vec<Color>) {
    match Assets::get("connections_game.toml") {
        Some(file) => {
            let content = std::str::from_utf8(file.data.as_ref())
                .expect("Failed to read connections_game.toml as UTF-8");

            let config: ConnectionsConfig =
                toml::from_str(content).expect("Failed to parse connections_game.toml");

            let mut rng = rand::rng();
            let mut selected_categories: Vec<&CategoryEntry> = config.categories.iter().collect();
            selected_categories.shuffle(&mut rng);
            let selected_categories: Vec<&CategoryEntry> =
                selected_categories.into_iter().take(3).collect();

            let mut items = Vec::new();
            let mut category_names = Vec::new();
            let mut category_colors = Vec::new();

            for (category_idx, category) in selected_categories.iter().enumerate() {
                category_names.push(category.name.clone());

                let color = if let Some(color_array) = category.color {
                    Color::srgb(color_array[0], color_array[1], color_array[2])
                } else {
                    let default_color = DEFAULT_COLORS[category_idx % DEFAULT_COLORS.len()];
                    Color::srgb(default_color[0], default_color[1], default_color[2])
                };
                category_colors.push(color);

                for item_text in &category.items {
                    items.push(Item {
                        text: item_text.clone(),
                        category: category_idx,
                    });
                }
            }

            (items, category_names, category_colors)
        }
        None => {
            error!("connections_game.toml not found in assets");
            (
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
                ],
                vec![
                    "FRUITS".to_string(),
                    "COLORS".to_string(),
                    "ANIMALS".to_string(),
                ],
                vec![
                    Color::srgb(
                        DEFAULT_COLORS[0][0],
                        DEFAULT_COLORS[0][1],
                        DEFAULT_COLORS[0][2],
                    ),
                    Color::srgb(
                        DEFAULT_COLORS[1][0],
                        DEFAULT_COLORS[1][1],
                        DEFAULT_COLORS[1][2],
                    ),
                    Color::srgb(
                        DEFAULT_COLORS[2][0],
                        DEFAULT_COLORS[2][1],
                        DEFAULT_COLORS[2][2],
                    ),
                ],
            )
        }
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
                let category_name = game_data.category_names[matched_category].clone();
                let category_color = game_data.category_colors[matched_category];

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
                            BackgroundColor(category_color),
                            CategoryGroup,
                            ConnectionsUI,
                        ))
                        .with_children(|parent| {
                            parent.spawn((
                                Text::new(category_name),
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
