# Monte Carlo Racetrack Agent

A visual reinforcement learning environment featuring Monte Carlo agents learning to navigate custom R-shaped racetracks using a native pygame interface.

## Features

- **Pygame Native Interface**: Smooth 60+ FPS real-time visualization
- **Monte Carlo Agent**: Reinforcement learning agent for policy evaluation
- **Custom R-Tracks**: Generate R-shaped tracks with random variations
- **Real-time Animation**: Watch your agent learn with smooth car movement
- **Interactive Controls**: Pause, reset, and navigate with keyboard shortcuts

## Quick Start

### Prerequisites

- Python 3.8 or higher
- Internet connection (for initial package download)

### One-Command Setup and Run

#### Windows (PowerShell)
```powershell
.\start.ps1
```

#### macOS/Linux (Terminal)
```bash
chmod +x start.sh
./start.sh
```

The script will:
- Check Python installation
- Create virtual environment if needed
- Install all required packages
- Launch the racetrack agent application

## Controls

### Main Menu
- `G` - Generate R-Track
- `T` - Start Training (requires generated track)
- `ESC` - Exit

### Track Generator
- `SPACE` - Generate R-Track
- `ESC` - Back to Menu
- Arrow keys to adjust parameters (if implemented)

### Training Mode
- `SPACE` - Pause/Resume training
- `R` - Reset current episode
- `ESC` - Back to Menu


## Technical Details

### Monte Carlo Method
The agent uses Monte Carlo policy evaluation to learn optimal actions:
- Explores random actions with probability ε (epsilon)
- Estimates state-action values from episode returns
- Applies discount factor γ to future rewards

### Track Structure
- **Start Line** (value 0): Green squares where episodes begin
- **Track** (value 1): Blue squares that the car can navigate
- **Finish Line** (value 2): Yellow squares marking episode completion
- **Out of Bounds** (value -1): Black squares representing walls/obstacles

### Agent Environment
- Car position tracked as (x, y) coordinates
- Velocity limited to maximum of 5 in any direction
- Actions are velocity adjustments: acceleration, deceleration, or no change
- Episode ends when car reaches finish line or hits out-of-bounds

## Package Requirements

```
numpy>=1.24.0
pydantic>=2.0.0
pygame>=2.0.0
```

## Project Structure

```
monte-carlo-agent/
├── agent_modules/
│   ├── mc_agent.py          # Monte Carlo agent implementation
│   └── models.py            # Agent configuration models
├── Sim_env_modules/
│   ├── racetrack.py         # Racetrack environment
│   └── models.py            # Environment configuration models
├── race_agent_gui.py         # Main pygame application
├── requirements.txt          # Python dependencies
├── start.sh                  # macOS/Linux setup script
├── start.ps1                 # Windows setup script
└── README.md                 # This file
```

## Advanced Usage

### Manual Setup (if scripts fail)

1. **Install Python 3.8+** from [python.org](https://python.org)

2. **Create virtual environment**:
```bash
   python -m venv venv
   ```

3. **Activate virtual environment**:
   - Windows: `venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`

4. **Install dependencies**:
```bash
   pip install -r requirements.txt
   ```

5. **Run the application**:
   ```bash
   python race_agent_gui.py
   ```

### Customizing Agent Parameters

You can modify the default agent parameters in `race_agent_gui.py`:

```python
# Agent parameters
self.episodes = 2000        # Training episodes
self.discount_factor = 0.95  # Future reward discount
self.epsilon = 0.1          # Exploration rate
```

### Customizing Track Generation

Modify the `generate_r_shape_track()` method to create different track patterns:

```python
# Track generation parameters
self.track_width = 20       # Grid width
self.track_height = 15      # Grid height
self.variation_intensity = 3 # Random variation level (0-10)
```

## Troubleshooting

### Common Issues

1. **"Python not found"**
   - Install Python from [python.org](https://python.org)
   - Ensure "Add Python to PATH" is checked during installation

2. **"pygame not found"**
   - Run: `pip install pygame>=2.0.0`

3. **Virtual environment issues**
   - Delete `venv` folder and rerun setup script
   - Ensure you have write permissions in current directory

4. **Track generation fails**
   - Check that track dimensions are reasonable (10-40 cells)
   - Ensure variation intensity is 0-10

### Performance Tips

- **Lower resolution**: Reduce CELL_SIZE for better performance
- **Fewer episodes**: Start with 500-1000 episodes for faster testing
- **Adjust animation speed**: Modify `animation_speed` parameter

### Getting Help

If you encounter issues:
1. Check that all files are in the correct directory structure
2. Verify Python version is 3.8 or higher
3. Ensure all dependencies are installed
4. Try running with manual setup if scripts fail

## Contributing

Contributions welcome! Areas needing improvement:
- Additional track generation algorithms
- Enhanced visualization features
- Performance optimizations
- Algorithm parameter tuning

## License

This project is open source. See individual files for license information.