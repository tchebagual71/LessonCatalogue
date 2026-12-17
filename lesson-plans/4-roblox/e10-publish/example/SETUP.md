# Setup for S4E10: the message board

Add this to the Tile Drop place from S4E09, or to a new Baseplate place. Names must
match exactly, including capital letters.

The `.luau` files are plain text. For each one: create the script object listed below,
open it, delete the default line, and paste the whole file in. (The `.server` /
`.client` part of a file name only says which kind of script it is.)

## Instances to create

| # | Where (Explorer) | Class | Name | Properties to set |
|---|---|---|---|---|
| 1 | Workspace | Part | `MessageBoard` | Anchored: on. Size: 12, 6, 1. Stand it upright near the lobby spawn, about 4 studs off the ground. |
| 2 | Workspace > MessageBoard | SurfaceGui | `SurfaceGui` | Face: whichever side faces the spawn. If the text does not show, try the other faces. |
| 3 | Workspace > MessageBoard > SurfaceGui | TextLabel | `BoardText` | Size: {1, 0},{1, 0}. TextScaled: on. TextWrapped: on. Text: `Write something!` |
| 4 | ReplicatedStorage | RemoteEvent | `BoardEvent` | Defaults. |
| 5 | StarterGui | ScreenGui | `BoardGui` | Defaults. |
| 6 | StarterGui > BoardGui | TextBox | `MessageBox` | AnchorPoint: 0.5, 1. Position: {0.5, -50},{1, -60}. Size: {0, 300},{0, 36}. Text: empty. PlaceholderText: `Write on the board (40 characters)`. ClearTextOnFocus: off. |
| 7 | StarterGui > BoardGui | TextButton | `SendButton` | AnchorPoint: 0.5, 1. Position: {0.5, 155},{1, -60}. Size: {0, 90},{0, 36}. Text: `Send` |
| 8 | StarterGui > BoardGui | TextLabel | `FeedbackLabel` | AnchorPoint: 0.5, 1. Position: {0.5, 0},{1, -20}. Size: {0, 420},{0, 28}. BackgroundTransparency: 1. Text: empty. TextColor3: white. |
| 9 | StarterGui > BoardGui | LocalScript | `BoardClient` | Paste `BoardClient.client.luau`. |
| 10 | ServerScriptService | Script | `BoardServer` | Paste `BoardServer.server.luau`. |

The positions put the text box at the bottom centre of the screen with the Send button
to its right and the feedback line under both. Move them if they cover something.

## Files in this folder

| File | Goes in | Kind |
|---|---|---|
| `BoardServer.server.luau` | ServerScriptService > BoardServer | Script |
| `BoardClient.client.luau` | StarterGui > BoardGui > BoardClient | LocalScript |
| `catch/BoardServer_staged_unfiltered.server.luau` | Replaces BoardServer only for the catch segment | Script |
| `catch/BoardClient_staged_client_filter.client.luau` | Replaces BoardClient only for the catch segment | LocalScript |
| `PRE_PUBLISH_CHECKLIST.md` | Not for Studio. The checklist you tick on camera. | |
| `PLAYTEST_NOTES.md` | Not for Studio. Note sheet and the note-to-prompt recipe. | |
| `tests/` | Not for Studio. Logic tests that run on the Luau command-line tool. | |

## Stand-in word

The tests and the staged client use the made-up word `rudeword` as the thing to block.
Use it on camera too. Never type real offensive words to "test the filter".
