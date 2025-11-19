use rust_embed::RustEmbed;

#[derive(RustEmbed)]
#[folder = "assets/"]
pub struct Assets;

#[allow(dead_code)]
pub mod palette {
    use bevy::prelude::*;
    pub const BLACK: Color = Color::srgb(0.4118, 0.3647, 0.3412); //#695D57
    pub const WHITE: Color = Color::srgb(0.9020, 0.8745, 0.8627); //#E6DFDC
    pub const BUTTON_BG: Color = Color::srgb(0.8157, 0.7882, 0.7765); //#D0C9C6
    pub const LIGHT_GREY: Color = Color::srgb(0.7255, 0.6980, 0.6863); //#B9B2AF
    pub const GREY: Color = Color::srgb(0.6275, 0.6000, 0.5882); //#A09996
    pub const RED: Color = Color::srgb(0.6980, 0.5020, 0.4118); //#B28069
    pub const BABY_PINK: Color = Color::srgb(0.7176, 0.5216, 0.4314); //#B7856E
    pub const GREEN: Color = Color::srgb(0.4235, 0.5020, 0.3608); //#6C805C
    pub const VIBRANT_GREEN: Color = Color::srgb(0.5373, 0.6157, 0.4745); //#899D79
    pub const BLUE: Color = Color::srgb(0.3725, 0.4902, 0.6078); //#5F7D9B
    pub const NORD_BLUE: Color = Color::srgb(0.3686, 0.3725, 0.3961); //#5E5F65
    pub const PURPLE: Color = Color::srgb(0.6510, 0.5216, 0.6510); //#A685A6
    pub const ORANGE: Color = Color::srgb(0.8000, 0.5137, 0.4235); //#CC836C
    pub const CYAN: Color = Color::srgb(0.4588, 0.6000, 0.5569); //#75998E
    pub const YELLOW: Color = Color::srgb(0.6627, 0.6353, 0.6235); //#A9A29F
    pub const LINE: Color = Color::srgb(0.8275, 0.8000, 0.7882); //#D3CCC9
    pub const BACKGROUND: Color = WHITE;
    pub const TEXT: Color = BLACK;
}
