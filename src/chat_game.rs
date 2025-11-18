use super::components::GameState;
use bevy::prelude::*;

pub struct ChatGamePlugin;

impl Plugin for ChatGamePlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(OnEnter(GameState::ChatGame), setup_chat_game)
            .add_systems(
                Update,
                (
                    handle_response_click,
                    update_button_interaction,
                    maintain_wrong_button_appearance,
                )
                    .run_if(in_state(GameState::ChatGame)),
            )
            .add_systems(OnExit(GameState::ChatGame), cleanup_chat_game);
    }
}

#[derive(Component)]
struct ChatGameRoot;

#[derive(Component)]
struct ChatMessagesContainer;

#[derive(Component)]
struct ResponsesContainer;

#[derive(Component)]
struct ResponseButton {
    response_id: usize,
}

#[derive(Component)]
struct WrongResponse;

#[derive(Component)]
struct ConversationStage(usize);

struct ConversationNode {
    friend_message: String,
    responses: Vec<Response>,
    correct_response_id: usize,
}

struct Response {
    text: String,
}

fn get_conversation() -> Vec<ConversationNode> {
    let mut nodes = Vec::new();

    nodes.push(ConversationNode {
        friend_message: "Message 1".to_string(),
        responses: vec![
            Response {
                text: "Correct response".to_string(),
            },
            Response {
                text: "Wrong response A".to_string(),
            },
            Response {
                text: "Wrong response B".to_string(),
            },
        ],
        correct_response_id: 0,
    });

    nodes.push(ConversationNode {
        friend_message: "Message 2".to_string(),
        responses: vec![
            Response {
                text: "Correct response".to_string(),
            },
            Response {
                text: "Wrong response A".to_string(),
            },
            Response {
                text: "Wrong response B".to_string(),
            },
        ],
        correct_response_id: 0,
    });
    nodes
}

fn setup_chat_game(mut commands: Commands) {
    commands
        .spawn((
            Node {
                width: Val::Percent(100.0),
                height: Val::Percent(100.0),
                flex_direction: FlexDirection::Column,
                ..default()
            },
            BackgroundColor(Color::srgb(0.11, 0.11, 0.13)), // Dark background
            ChatGameRoot,
            ConversationStage(0),
        ))
        .with_children(|parent| {
            parent
                .spawn((
                    Node {
                        width: Val::Percent(100.0),
                        height: Val::Px(60.0),
                        flex_direction: FlexDirection::Row,
                        align_items: AlignItems::Center,
                        padding: UiRect::all(Val::Px(15.0)),
                        ..default()
                    },
                    BackgroundColor(Color::srgb(0.15, 0.15, 0.17)),
                ))
                .with_children(|header| {
                    // Contact avatar (circle)
                    header.spawn((
                        Node {
                            width: Val::Px(40.0),
                            height: Val::Px(40.0),
                            margin: UiRect::right(Val::Px(12.0)),
                            border: UiRect::all(Val::Px(2.0)),
                            ..default()
                        },
                        BackgroundColor(Color::srgb(0.3, 0.6, 0.9)),
                        BorderColor::all(Color::srgb(0.4, 0.7, 1.0)),
                        BorderRadius::all(Val::Px(20.0)),
                    ));

                    // Contact name
                    header.spawn((
                        Text::new("Best Friend"),
                        TextFont {
                            font_size: 20.0,
                            ..default()
                        },
                        TextColor(Color::WHITE),
                    ));
                });

            parent
                .spawn((
                    Node {
                        width: Val::Percent(100.0),
                        flex_direction: FlexDirection::Column,
                        justify_content: JustifyContent::FlexEnd, // Align messages to bottom
                        padding: UiRect::all(Val::Px(15.0)),
                        overflow: Overflow::clip_y(), // Clip overflow at top
                        min_height: Val::Px(0.0),     // Allow shrinking
                        ..default()
                    },
                    ChatMessagesContainer,
                ))
                .with_children(|messages| {
                    spawn_friend_message(messages, &get_conversation()[0].friend_message);
                });

            parent
                .spawn((
                    Node {
                        width: Val::Percent(100.0),
                        flex_direction: FlexDirection::Column,
                        padding: UiRect::all(Val::Px(15.0)),
                        row_gap: Val::Px(10.0),
                        flex_shrink: 0.0, // Prevent shrinking
                        ..default()
                    },
                    BackgroundColor(Color::srgb(0.13, 0.13, 0.15)),
                    ResponsesContainer,
                ))
                .with_children(|responses| {
                    // Spawn the three response buttons
                    for (idx, response) in get_conversation()[0].responses.iter().enumerate() {
                        spawn_response_button(responses, &response.text, idx);
                    }
                });
        });
}

fn spawn_friend_message(parent: &mut ChildSpawnerCommands, text: &str) {
    parent
        .spawn((Node {
            width: Val::Percent(100.0),
            flex_direction: FlexDirection::Row,
            justify_content: JustifyContent::FlexStart,
            margin: UiRect::bottom(Val::Px(12.0)),
            ..default()
        },))
        .with_children(|row| {
            row.spawn((
                Node {
                    max_width: Val::Percent(70.0),
                    padding: UiRect::all(Val::Px(12.0)),
                    ..default()
                },
                BackgroundColor(Color::srgb(0.25, 0.25, 0.28)), // Gray bubble for friend
                BorderRadius::all(Val::Px(18.0)),
            ))
            .with_children(|bubble| {
                bubble.spawn((
                    Text::new(text),
                    TextFont {
                        font_size: 16.0,
                        ..default()
                    },
                    TextColor(Color::WHITE),
                    TextLayout::new_with_justify(Justify::Left),
                ));
            });
        });
}

fn spawn_player_message(parent: &mut ChildSpawnerCommands, text: &str) {
    parent
        .spawn((Node {
            width: Val::Percent(100.0),
            flex_direction: FlexDirection::Row,
            justify_content: JustifyContent::FlexEnd,
            margin: UiRect::bottom(Val::Px(12.0)),
            ..default()
        },))
        .with_children(|row| {
            row.spawn((
                Node {
                    max_width: Val::Percent(70.0),
                    padding: UiRect::all(Val::Px(12.0)),
                    ..default()
                },
                BackgroundColor(Color::srgb(0.2, 0.5, 0.9)),
                BorderRadius::all(Val::Px(18.0)),
            ))
            .with_children(|bubble| {
                bubble.spawn((
                    Text::new(text),
                    TextFont {
                        font_size: 16.0,
                        ..default()
                    },
                    TextColor(Color::WHITE),
                    TextLayout::new_with_justify(Justify::Left),
                ));
            });
        });
}

fn spawn_response_button(parent: &mut ChildSpawnerCommands, text: &str, response_id: usize) {
    parent
        .spawn((
            Button,
            Node {
                width: Val::Percent(100.0),
                padding: UiRect::all(Val::Px(15.0)),
                justify_content: JustifyContent::Center,
                align_items: AlignItems::Center,
                ..default()
            },
            BackgroundColor(Color::srgb(0.2, 0.2, 0.22)),
            BorderRadius::all(Val::Px(12.0)),
            ResponseButton { response_id },
        ))
        .with_children(|button| {
            button.spawn((
                Text::new(text),
                TextFont {
                    font_size: 15.0,
                    ..default()
                },
                TextColor(Color::WHITE),
                TextLayout::new_with_justify(Justify::Center),
            ));
        });
}

fn update_button_interaction(
    mut interaction_query: Query<
        (&Interaction, &mut BackgroundColor, Has<WrongResponse>),
        (Changed<Interaction>, With<ResponseButton>),
    >,
) {
    for (interaction, mut color, is_wrong) in &mut interaction_query {
        if is_wrong {
            *color = BackgroundColor(Color::srgb(0.15, 0.15, 0.15));
        } else {
            match *interaction {
                Interaction::Pressed => {
                    *color = BackgroundColor(Color::srgb(0.15, 0.4, 0.7));
                }
                Interaction::Hovered => {
                    *color = BackgroundColor(Color::srgb(0.25, 0.25, 0.27));
                }
                Interaction::None => {
                    *color = BackgroundColor(Color::srgb(0.2, 0.2, 0.22));
                }
            }
        }
    }
}

fn maintain_wrong_button_appearance(
    mut wrong_buttons: Query<&mut BackgroundColor, (With<ResponseButton>, With<WrongResponse>)>,
) {
    for mut color in &mut wrong_buttons {
        *color = BackgroundColor(Color::srgb(0.15, 0.15, 0.15));
    }
}

fn handle_response_click(
    mut commands: Commands,
    interaction_query: Query<
        (Entity, &Interaction, &ResponseButton, Has<WrongResponse>),
        (Changed<Interaction>, With<Button>),
    >,
    mut stage_query: Query<&mut ConversationStage>,
    messages_container: Query<Entity, With<ChatMessagesContainer>>,
    responses_container: Query<Entity, With<ResponsesContainer>>,
    response_buttons: Query<Entity, With<ResponseButton>>,
) {
    for (button_entity, interaction, response_button, is_wrong) in &interaction_query {
        if *interaction == Interaction::Pressed && !is_wrong {
            let Ok(mut stage) = stage_query.single_mut() else {
                continue;
            };
            let conversation = get_conversation();

            if stage.0 >= conversation.len() {
                continue;
            }

            let current_node = &conversation[stage.0];
            let selected_response = &current_node.responses[response_button.response_id];

            if response_button.response_id == current_node.correct_response_id {
                let Ok(messages_entity) = messages_container.single() else {
                    continue;
                };
                commands.entity(messages_entity).with_children(|parent| {
                    spawn_player_message(parent, &selected_response.text);
                });

                stage.0 += 1;

                if stage.0 < conversation.len() {
                    let next_node = &conversation[stage.0];
                    commands.entity(messages_entity).with_children(|parent| {
                        spawn_friend_message(parent, &next_node.friend_message);
                    });

                    let Ok(responses_entity) = responses_container.single() else {
                        continue;
                    };

                    for entity in response_buttons.iter() {
                        commands.entity(entity).despawn();
                    }

                    commands.entity(responses_entity).with_children(|parent| {
                        for (idx, response) in next_node.responses.iter().enumerate() {
                            spawn_response_button(parent, &response.text, idx);
                        }
                    });
                } else {
                    show_completion_message(&mut commands, &responses_container, &response_buttons);
                }
            } else {
                commands.entity(button_entity).insert((
                    WrongResponse,
                    BackgroundColor(Color::srgb(0.15, 0.15, 0.15)),
                ));
            }
        }
    }
}

fn show_completion_message(
    commands: &mut Commands,
    responses_container: &Query<Entity, With<ResponsesContainer>>,
    response_buttons: &Query<Entity, With<ResponseButton>>,
) {
    for entity in response_buttons.iter() {
        commands.entity(entity).despawn();
    }

    let Ok(container_entity) = responses_container.single() else {
        return;
    };
    commands.entity(container_entity).with_children(|parent| {
        parent
            .spawn((
                Node {
                    width: Val::Percent(100.0),
                    padding: UiRect::all(Val::Px(20.0)),
                    justify_content: JustifyContent::Center,
                    align_items: AlignItems::Center,
                    ..default()
                },
                BackgroundColor(Color::srgb(0.2, 0.6, 0.3)),
                BorderRadius::all(Val::Px(12.0)),
            ))
            .with_children(|msg| {
                msg.spawn((
                    Text::new("Congratulations you navigated the conversation Safely!"),
                    TextFont {
                        font_size: 16.0,
                        ..default()
                    },
                    TextColor(Color::WHITE),
                    TextLayout::new_with_justify(Justify::Center),
                ));
            });
    });
}

fn cleanup_chat_game(mut commands: Commands, query: Query<Entity, With<ChatGameRoot>>) {
    for entity in query.iter() {
        commands.entity(entity).despawn();
    }
}
