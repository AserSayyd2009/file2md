import json

from app.config import ConfigManager, Settings


def test_existing_settings_get_light_theme_default(tmp_path):
    settings_path = tmp_path / "settings.json"
    settings_path.write_text(json.dumps({"output_directory": "old-output"}), encoding="utf-8")
    settings = ConfigManager(settings_path).load()
    assert settings.output_directory == "old-output"
    assert settings.theme == "light"


def test_appearance_setting_is_persisted(tmp_path):
    settings_path = tmp_path / "settings.json"
    manager = ConfigManager(settings_path)
    settings = Settings(theme="dark")
    assert manager.save(settings)
    assert manager.load().theme == "dark"
    assert not settings_path.with_suffix(".json.tmp").exists()


def test_invalid_appearance_defaults_to_light():
    assert Settings.from_dict({"theme": "invalid"}).theme == "light"
