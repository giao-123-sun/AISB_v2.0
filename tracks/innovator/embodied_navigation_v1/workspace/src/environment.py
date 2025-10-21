#!/usr/bin/env python3
"""
Navigation environment wrapper and utilities.
"""

import numpy as np
import json
import random
from pathlib import Path
import gym
from gym import spaces


class NavigationEnvironment:
    """Simulated navigation environment for embodied AI task."""

    def __init__(self, test_data_path=None):
        self.test_data_path = test_data_path
        self.action_space = spaces.Discrete(4)  # forward, left, right, stop
        self.observation_space = spaces.Box(
            low=0, high=255, shape=(3, 224, 224), dtype=np.uint8
        )

        # Environment parameters
        self.max_steps = 200
        self.current_step = 0
        self.success_threshold = 0.5  # meters

        # Load test environments if provided
        self.test_environments = self._load_test_environments()
        self.current_env_idx = 0

    def _load_test_environments(self):
        """Load test environment configurations."""
        if self.test_data_path and Path(self.test_data_path).exists():
            try:
                with open(Path(self.test_data_path) / "environments.json", 'r') as f:
                    return json.load(f)
            except:
                pass

        # Generate synthetic test environments if none provided
        return self._generate_synthetic_environments(100)

    def _generate_synthetic_environments(self, num_envs):
        """Generate synthetic navigation environments."""
        environments = []
        for i in range(num_envs):
            env = {
                'id': f'synthetic_{i}',
                'layout': 'random',
                'size': (10, 10),
                'start_pos': [random.uniform(0, 9), random.uniform(0, 9)],
                'goal_pos': [random.uniform(0, 9), random.uniform(0, 9)],
                'obstacles': []
            }
            environments.append(env)
        return environments

    def reset(self):
        """Reset environment to initial state."""
        # Select environment
        if self.test_environments:
            env_config = random.choice(self.test_environments)
            self.current_env_config = env_config
        else:
            self.current_env_config = self._generate_synthetic_environments(1)[0]

        # Reset state
        self.agent_pos = self.current_env_config['start_pos'].copy()
        self.goal_pos = self.current_env_config['goal_pos'].copy()
        self.current_step = 0
        self.trajectory = [self.agent_pos.copy()]

        # Generate initial observation
        observation = self._generate_observation()

        return observation

    def step(self, action):
        """Execute one step in the environment."""
        self.current_step += 1

        # Execute action
        if action == 0:  # forward
            self._move_forward()
        elif action == 1:  # left
            self._turn_left()
        elif action == 2:  # right
            self._turn_right()
        elif action == 3:  # stop
            pass

        self.trajectory.append(self.agent_pos.copy())

        # Check if reached goal
        distance_to_goal = np.linalg.norm(
            np.array(self.agent_pos) - np.array(self.goal_pos)
        )
        success = distance_to_goal < self.success_threshold

        # Check termination conditions
        done = success or self.current_step >= self.max_steps

        # Calculate reward
        if success:
            reward = 10.0
        elif done:
            reward = -1.0
        else:
            # Progress reward based on distance reduction
            prev_dist = np.linalg.norm(
                np.array(self.trajectory[-2]) - np.array(self.goal_pos)
            )
            reward = (prev_dist - distance_to_goal) * 0.1 - 0.01  # Small step penalty

        # Generate observation
        observation = self._generate_observation()

        # Calculate SPL (Success weighted by Path Length)
        if success:
            optimal_path_length = np.linalg.norm(
                np.array(self.current_env_config['start_pos']) - np.array(self.goal_pos)
            )
            actual_path_length = len(self.trajectory)
            spl = optimal_path_length / max(actual_path_length, optimal_path_length)
        else:
            spl = 0.0

        info = {
            'success': success,
            'distance_to_goal': distance_to_goal,
            'spl': spl,
            'steps': self.current_step,
            'optimal_path_length': np.linalg.norm(
                np.array(self.current_env_config['start_pos']) - np.array(self.goal_pos)
            )
        }

        return observation, reward, done, info

    def _generate_observation(self):
        """Generate visual observation."""
        # Create synthetic RGB observation
        # In a real implementation, this would render the 3D environment
        observation = np.random.randint(0, 256, (3, 224, 224), dtype=np.uint8)

        # Add some structure to make it learnable
        # Simulate goal direction in the observation
        goal_direction = np.array(self.goal_pos) - np.array(self.agent_pos)
        goal_direction = goal_direction / (np.linalg.norm(goal_direction) + 1e-8)

        # Add goal information to the center of the image
        center_x, center_y = 112, 112
        observation[:, center_y-10:center_y+10, center_x-10:center_x+10] = \
            int(255 * (goal_direction[0] + 1) / 2)

        return observation

    def _move_forward(self):
        """Move agent forward."""
        # Simple forward movement in current direction
        direction = np.array([1.0, 0.0])  # Simplified - assuming facing east
        new_pos = np.array(self.agent_pos) + direction * 0.25

        # Check boundaries
        new_pos = np.clip(new_pos, 0, 9.9)
        self.agent_pos = new_pos.tolist()

    def _turn_left(self):
        """Turn agent left."""
        # Simplified - modify position slightly to simulate turning
        self.agent_pos[0] += 0.1
        self.agent_pos[0] = min(self.agent_pos[0], 9.9)

    def _turn_right(self):
        """Turn agent right."""
        # Simplified - modify position slightly to simulate turning
        self.agent_pos[0] -= 0.1
        self.agent_pos[0] = max(self.agent_pos[0], 0.0)