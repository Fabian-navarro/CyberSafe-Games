use super::components::{GameState, LastGameState};
use bevy::prelude::*;

pub struct WinScreenPlugin;

impl Plugin for WinScreenPlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(OnEnter(GameState::WinScreen), setup_win_screen)
            .add_systems(
                Update,
                win_screen_action.run_if(in_state(GameState::WinScreen)),
            )
            .add_systems(OnExit(GameState::WinScreen), cleanup_win_screen);
    }
}

#[derive(Component)]
struct WinScreenEntity;

#[derive(Component)]
enum WinScreenButton {
    Replay,
    MainMenu,
}

const NORMAL_BUTTON: Color = Color::srgb(0.15, 0.15, 0.15);
const HOVERED_BUTTON: Color = Color::srgb(0.25, 0.25, 0.25);
const PRESSED_BUTTON: Color = Color::srgb(0.35, 0.75, 0.35);

fn setup_win_screen(mut commands: Commands) {
    commands
        .spawn((
            Node {
                width: Val::Percent(100.0),
                height: Val::Percent(100.0),
                align_items: AlignItems::Center,
                justify_content: JustifyContent::Center,
                ..default()
            },
            BackgroundColor(Color::srgba(0.0, 0.0, 0.0, 0.8)),
            WinScreenEntity,
        ))
        .with_children(|parent| {
            parent
                .spawn((
                    Node {
                        flex_direction: FlexDirection::Column,
                        align_items: AlignItems::Center,
                        padding: UiRect::all(Val::Px(40.0)),
                        row_gap: Val::Px(30.0),
                        border: UiRect::all(Val::Px(3.0)),
                        ..default()
                    },
                    BackgroundColor(Color::srgb(0.1, 0.1, 0.1)),
                    BorderColor::all(Color::srgb(0.3, 0.7, 0.3)),
                ))
                .with_children(|parent| {
                    // Win message
                    parent.spawn((
                        Text::new("🎉 Congratulations! 🎉"),
                        TextFont {
                            font_size: 50.0,
                            ..default()
                        },
                        TextColor(Color::srgb(0.3, 0.9, 0.3)),
                        Node {
                            margin: UiRect::bottom(Val::Px(10.0)),
                            ..default()
                        },
                    ));

                    parent.spawn((
                        Text::new("You completed the challenge!"),
                        TextFont {
                            font_size: 24.0,
                            ..default()
                        },
                        TextColor(Color::WHITE),
                        Node {
                            margin: UiRect::bottom(Val::Px(20.0)),
                            ..default()
                        },
                    ));

                    // Replay button
                    parent
                        .spawn((
                            Button,
                            Node {
                                width: Val::Px(250.0),
                                height: Val::Px(60.0),
                                justify_content: JustifyContent::Center,
                                align_items: AlignItems::Center,
                                border: UiRect::all(Val::Px(2.0)),
                                ..default()
                            },
                            BackgroundColor(NORMAL_BUTTON),
                            BorderColor::all(Color::WHITE),
                            WinScreenButton::Replay,
                        ))
                        .with_children(|parent| {
                            parent.spawn((
                                Text::new("Play Again"),
                                TextFont {
                                    font_size: 24.0,
                                    ..default()
                                },
                                TextColor(Color::WHITE),
                            ));
                        });

                    // Main menu button
                    parent
                        .spawn((
                            Button,
                            Node {
                                width: Val::Px(250.0),
                                height: Val::Px(60.0),
                                justify_content: JustifyContent::Center,
                                align_items: AlignItems::Center,
                                border: UiRect::all(Val::Px(2.0)),
                                ..default()
                            },
                            BackgroundColor(NORMAL_BUTTON),
                            BorderColor::all(Color::WHITE),
                            WinScreenButton::MainMenu,
                        ))
                        .with_children(|parent| {
                            parent.spawn((
                                Text::new("Main Menu"),
                                TextFont {
                                    font_size: 24.0,
                                    ..default()
                                },
                                TextColor(Color::WHITE),
                            ));
                        });
                });
        });
}

fn win_screen_action(
    mut interaction_query: Query<
        (&Interaction, &WinScreenButton, &mut BackgroundColor),
        Changed<Interaction>,
    >,
    mut next_state: ResMut<NextState<GameState>>,
    last_game_state: Res<LastGameState>,
) {
    for (interaction, button_type, mut color) in &mut interaction_query {
        match *interaction {
            Interaction::Pressed => {
                *color = BackgroundColor(PRESSED_BUTTON);
                match button_type {
                    WinScreenButton::Replay => {
                        next_state.set(last_game_state.game_state);
                    }
                    WinScreenButton::MainMenu => {
                        next_state.set(GameState::Menu);
                    }
                }
            }
            Interaction::Hovered => {
                *color = BackgroundColor(HOVERED_BUTTON);
            }
            Interaction::None => {
                *color = BackgroundColor(NORMAL_BUTTON);
            }
        }
    }
}

fn cleanup_win_screen(mut commands: Commands, query: Query<Entity, With<WinScreenEntity>>) {
    for entity in &query {
        commands.entity(entity).despawn();
    }
}
