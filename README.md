# Dalamud plugins

Add this link in game under `/xlsettings` > **Experimental** > **Custom Plugin Repositories**:

```
https://raw.githubusercontent.com/iae-st/DalamudPlugins/main/pluginmaster.json
```

| Plugin | What it does |
|---|---|
| [BGM Split](https://github.com/iae-st/BgmSplit) | Puts the game's BGM on its own audio source for OBS. |

## Add a plugin

Add its `owner/name` on a new line in `plugins.txt`. Its latest GitHub release needs `latest.zip` and the plugin's manifest `.json`, which is what DalamudPackager creates. `pluginmaster.json` is generated every hour, so do not edit it by hand.
