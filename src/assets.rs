use rust_embed::RustEmbed;

#[derive(RustEmbed)]
#[folder = "assets/"]
pub struct Assets;

#[allow(dead_code)]
pub mod palette {
    use bevy::prelude::*;

    pub const BLACK: Color = Color::srgb(0.0000, 0.0000, 0.0000); //#000000
    pub const WHITE: Color = Color::srgb(1.0000, 1.0000, 1.0000); //#FFFFFF
    pub const BUTTON_BG: Color = Color::srgb(0.0000, 0.4667, 0.7333); //#0077BB
    pub const GREY: Color = Color::srgb(0.5333, 0.5333, 0.5333); //#888888
    pub const LIGHT_GREY: Color = Color::srgb(0.8667, 0.8667, 0.8667); //#DDDDDD
    pub const RED: Color = Color::srgb(0.9333, 0.4000, 0.4667); //#EE6677
    pub const BABY_PINK: Color = Color::srgb(1.0000, 0.6667, 0.7333); //#FFAABB
    pub const GREEN: Color = Color::srgb(0.1333, 0.5333, 0.2000); //#228833
    pub const VIBRANT_GREEN: Color = Color::srgb(0.6667, 0.9333, 0.4667); //#AAEE77
    pub const BLUE: Color = Color::srgb(0.0000, 0.4667, 0.7333); //#0077BB
    pub const NORD_BLUE: Color = Color::srgb(0.5059, 0.6314, 0.7569); //#81A1C1
    pub const PURPLE: Color = Color::srgb(0.6667, 0.2000, 0.4667); //#AA3377
    pub const ORANGE: Color = Color::srgb(0.9333, 0.4667, 0.2000); //#EE7733
    pub const CYAN: Color = Color::srgb(0.2000, 0.7333, 0.9333); //#33BBEE
    pub const YELLOW: Color = Color::srgb(1.0000, 0.8000, 0.0000); //#FFCC00
    pub const BACKGROUND: Color = Color::srgb(0.8980, 0.9137, 0.9412); //#E5E9F0
    pub const TEXT: Color = Color::srgb(0.2000, 0.2000, 0.2000); //#333333
}
