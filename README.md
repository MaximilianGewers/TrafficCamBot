# TrafficCamBot

Project runs on Python 3.11

## Setup

1. Update apt

```
sudo apt update
```

2. Install Python

```
sudo apt install python3.11 python3.11-venv python3.11-pip
```

3. Navigate to your project and copy this repository into it.
4. Run the install step which creates the virtual environment and installs dependencies

```
make install
```

5. Create a `.env` file in the root of the project and fill the variables.
   Use TrafficCamBot for production and TrafficCamBotTest for testing.

## Run the bot

1. ssh into the machine with `ssh zu@rp-2.thezoo`. Password can be found in Bitwarden.
2. Start the bot

```
make start
```

3. Stop the bot

```
make stop
```

## Development

You can run `make snap` to send a snap to the bot. This will save a video to the project without needing to go through
slack. 
