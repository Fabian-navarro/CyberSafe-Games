use super::components::GameState;
use bevy::{ecs::relationship::RelatedSpawnerCommands, prelude::*};

pub struct MenuPlugin;

impl Plugin for MenuPlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(OnEnter(GameState::Menu), setup_menu)
            .add_systems(Update, menu_action.run_if(in_state(GameState::Menu)))
            .add_systems(OnExit(GameState::Menu), cleanup_menu);
    }
}

// Marker component for menu entities
#[derive(Component)]
struct MenuEntity;

// Component to identify which button corresponds to which game
#[derive(Component)]
enum MenuButton {
    ChatGame,
    ConnectionsGame,
    SortGame,
}

const NORMAL_BUTTON: Color = Color::srgb(0.15, 0.15, 0.15);
const HOVERED_BUTTON: Color = Color::srgb(0.25, 0.25, 0.25);
const PRESSED_BUTTON: Color = Color::srgb(0.35, 0.75, 0.35);

pub fn setup_menu(mut commands: Commands) {
    // Root container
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
            MenuEntity,
        ))
        .with_children(|parent| {
            // Title
            parent.spawn((
                Text::new("Select a Game"),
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

            // Chat Game Button
            spawn_button(parent, "Chat Game", MenuButton::ChatGame);

            // Connections Game Button
            spawn_button(parent, "Connections Game", MenuButton::ConnectionsGame);

            // Sort Game Button
            spawn_button(parent, "Sort Game", MenuButton::SortGame);
        });
}

fn spawn_button(parent: &mut RelatedSpawnerCommands<ChildOf>, text: &str, button_type: MenuButton) {
    parent
        .spawn((
            Button,
            Node {
                width: Val::Px(300.0),
                height: Val::Px(65.0),
                margin: UiRect::all(Val::Px(10.0)),
                justify_content: JustifyContent::Center,
                align_items: AlignItems::Center,
                ..default()
            },
            BackgroundColor(NORMAL_BUTTON),
            button_type,
        ))
        .with_children(|parent| {
            parent.spawn((
                Text::new(text),
                TextFont {
                    font_size: 30.0,
                    ..default()
                },
                TextColor(Color::WHITE),
            ));
        });
}

pub fn menu_action(
    mut interaction_query: Query<
        (&Interaction, &mut BackgroundColor, &MenuButton),
        Changed<Interaction>,
    >,
    mut next_state: ResMut<NextState<GameState>>,
) {
    for (interaction, mut color, button) in &mut interaction_query {
        match *interaction {
            Interaction::Pressed => {
                *color = PRESSED_BUTTON.into();
                // Change state based on which button was pressed
                match button {
                    MenuButton::ChatGame => next_state.set(GameState::ChatGame),
                    MenuButton::ConnectionsGame => next_state.set(GameState::ConnectionsGame),
                    MenuButton::SortGame => next_state.set(GameState::SortGame),
                }
            }
            Interaction::Hovered => {
                *color = HOVERED_BUTTON.into();
            }
            Interaction::None => {
                *color = NORMAL_BUTTON.into();
            }
        }
    }
}

pub fn cleanup_menu(mut commands: Commands, menu_query: Query<Entity, With<MenuEntity>>) {
    for entity in &menu_query {
        commands.entity(entity).despawn();
    }
}
