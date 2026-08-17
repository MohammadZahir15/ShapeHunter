# 🎯 Shape Hunter

A real-time multiplayer reflex game built with **Python** and **Pygame**. Shapes spawn on screen and players race to click the highest-value ones before they disappear — all while stress and stamina mechanics mess with your mouse and your vision.

![Shape Hunter demo](demo.gif)

## How it works

- Two players connect to a small TCP game server and play head-to-head in real time.
- Colored shapes spawn at random positions and expire after a few seconds. Clicking one scores points based on its value (some are negative — avoid those!).
- **Shield** shapes make you immune to negative-score shapes for a few seconds.
- **Ice** shapes freeze your opponent, stopping them from playing for a moment.
- A **stamina** meter drains as you click and slowly regenerates when you're idle. Low stamina triggers penalties: the screen darkens, some shapes become hidden, and clicking may be blocked entirely.
- A **stress** meter rises when you miss or hit bad shapes. High stress distorts your mouse (slowed movement, jumpy jumps, a trailing cursor) and eventually starts spawning fake "illusion" shapes to bait you.
- Highest score when the timer runs out wins.

## Requirements

- Python 3.10+
- [Pygame](https://www.pygame.org/) 2.5+

Install dependencies with:

```bash
pip install -r requirements.txt
```

## Running the game

The game uses a client/server model — start the server once, then run the client once per player (on the same machine for local testing, or on separate machines on the same network).

**1. Start the server**

```bash
python server.py
```

By default it listens on `127.0.0.1:8084` (see `common.py` to change host/port).

**2. Start two clients** (in separate terminals, or on two machines pointed at the server's IP)

```bash
python client.py
```

In the menu, one player clicks **Create lobby** and the other clicks **Join lobby**. The match starts automatically once both players are connected.

## Controls

| Action | Input |
|---|---|
| Click a shape | Left mouse button |
| Return to menu / forfeit | `Esc` |

## Project structure

```
shape_hunter/
├── client.py       # Pygame client: rendering, input, UI state machine
├── server.py        # TCP server: lobby matchmaking and message routing
├── games.py          # Game class: shape spawning and per-tick game logic
├── player.py         # Player class: score, stamina, stress, effects
├── Shape.py           # Shape/Shield/Ice/Illusion sprite classes
├── ui_class.py         # Buttons, bars, cursor, ripple effects, result menu
├── common.py            # Shared constants, colors, message types
├── images/                # Sprites and cursor art
└── requirements.txt
```

## Known limitations / roadmap

- Currently only 2 players per match are supported end-to-end (`MAX_PLAYERS` in `common.py` is defined for a future 3–4 player mode but the lobby logic doesn't use it yet).
- The **Replay** button in the main menu is a placeholder and doesn't do anything yet.
- A few message types (`MSG_REPLAY`, `MSG_LOBBY_INFO`, `MSG_SPECTATOR_JOIN`) are defined for planned features that aren't wired up yet.
- Game state is sent over the network using Python's `pickle`, which is simple but only safe on a trusted local network — don't expose the server to the public internet as-is.

## License

This project is licensed under the [MIT License](LICENSE).
