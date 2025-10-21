#!/usr/bin/env python3
"""
Baseline implementation for embodied navigation task.
This script provides training and evaluation functionality.
"""

import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
from environment import NavigationEnvironment
from agent import NavigationAgent
import json
import sys
import os
from pathlib import Path


class BaselineTrainer:
    """Baseline trainer for navigation agent."""

    def __init__(self, env, agent):
        self.env = env
        self.agent = agent
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    def train(self, num_episodes=1000):
        """Train the baseline agent."""
        print(f"Training baseline agent for {num_episodes} episodes...")

        for episode in range(num_episodes):
            obs = self.env.reset()
            episode_reward = 0
            done = False

            while not done:
                action = self.agent.act(obs)
                next_obs, reward, done, info = self.env.step(action)

                # Store experience and train
                self.agent.learn(obs, action, reward, next_obs, done)

                obs = next_obs
                episode_reward += reward

            if episode % 100 == 0:
                print(f"Episode {episode}, Reward: {episode_reward:.2f}")

    def evaluate(self, num_episodes=100):
        """Evaluate the agent."""
        print(f"Evaluating agent for {num_episodes} episodes...")

        success_count = 0
        total_spl = 0
        total_path_length = 0

        for episode in range(num_episodes):
            obs = self.env.reset()
            done = False
            path_length = 0

            while not done:
                action = self.agent.act(obs, training=False)
                obs, reward, done, info = self.env.step(action)
                path_length += 1

            if info.get('success', False):
                success_count += 1
                total_spl += info.get('spl', 0)

            total_path_length += path_length

        success_rate = success_count / num_episodes
        avg_spl = total_spl / num_episodes if num_episodes > 0 else 0
        avg_path_length = total_path_length / num_episodes if num_episodes > 0 else 0

        return {
            'success_rate': success_rate,
            'avg_spl': avg_spl,
            'avg_path_length': avg_path_length
        }


def main():
    """Main training and evaluation script."""
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--mode', choices=['train', 'eval'], default='eval')
    parser.add_argument('--episodes', type=int, default=100)
    parser.add_argument('--test_data', type=str, help='Path to test data directory')
    parser.add_argument('--output', type=str, help='Output file for results')

    args = parser.parse_args()

    # Initialize environment and agent
    env = NavigationEnvironment(test_data_path=args.test_data)
    agent = NavigationAgent()

    trainer = BaselineTrainer(env, agent)

    if args.mode == 'train':
        trainer.train(num_episodes=args.episodes)

    # Evaluate and output results
    results = trainer.evaluate(num_episodes=args.episodes)

    # Output JSON results for evaluation harness
    json_results = {
        'score': results['success_rate'],
        'success_rate': results['success_rate'],
        'avg_spl': results['avg_spl'],
        'avg_path_length': results['avg_path_length'],
        'metrics': results
    }

    if args.output:
        with open(args.output, 'w') as f:
            json.dump(json_results, f, indent=2)
    else:
        print(json.dumps(json_results, indent=2))


if __name__ == '__main__':
    main()