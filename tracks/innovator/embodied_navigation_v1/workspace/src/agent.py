#!/usr/bin/env python3
"""
Baseline navigation agent implementation.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
import random
from collections import deque


class NavigationCNN(nn.Module):
    """CNN for visual feature extraction from navigation observations."""

    def __init__(self, observation_shape=(3, 224, 224), hidden_dim=512):
        super().__init__()
        self.observation_shape = observation_shape

        self.conv_layers = nn.Sequential(
            nn.Conv2d(observation_shape[0], 32, kernel_size=8, stride=4),
            nn.ReLU(),
            nn.Conv2d(32, 64, kernel_size=4, stride=2),
            nn.ReLU(),
            nn.Conv2d(64, 64, kernel_size=3, stride=1),
            nn.ReLU()
        )

        # Calculate conv output size
        with torch.no_grad():
            dummy_input = torch.zeros(1, *observation_shape)
            conv_out = self.conv_layers(dummy_input)
            self.conv_output_size = conv_out.view(1, -1).size(1)

        self.fc = nn.Linear(self.conv_output_size, hidden_dim)

    def forward(self, x):
        x = self.conv_layers(x)
        x = x.view(x.size(0), -1)
        x = self.fc(x)
        return x


class NavigationAgent:
    """Baseline navigation agent using DQN."""

    def __init__(self, observation_shape=(3, 224, 224), action_size=4, lr=1e-4):
        self.observation_shape = observation_shape
        self.action_size = action_size
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

        # Neural networks
        self.feature_extractor = NavigationCNN(observation_shape).to(self.device)
        self.q_network = nn.Linear(512, action_size).to(self.device)
        self.target_network = nn.Linear(512, action_size).to(self.device)

        # Copy parameters to target network
        self.target_network.load_state_dict(self.q_network.state_dict())

        self.optimizer = optim.Adam(
            list(self.feature_extractor.parameters()) + list(self.q_network.parameters()),
            lr=lr
        )

        # Experience replay
        self.memory = deque(maxlen=10000)
        self.batch_size = 32
        self.gamma = 0.99
        self.epsilon = 1.0
        self.epsilon_min = 0.1
        self.epsilon_decay = 0.995

        self.training_step = 0

    def act(self, observation, training=True):
        """Select action using epsilon-greedy policy."""
        if training and random.random() < self.epsilon:
            return random.randrange(self.action_size)

        # Process observation
        if len(observation.shape) == 3:
            observation = torch.FloatTensor(observation).unsqueeze(0).to(self.device)
        else:
            observation = torch.FloatTensor(observation).to(self.device)

        with torch.no_grad():
            features = self.feature_extractor(observation)
            q_values = self.q_network(features)
            return q_values.argmax().item()

    def learn(self, state, action, reward, next_state, done):
        """Learn from experience using DQN update."""
        # Store experience
        self.memory.append((state, action, reward, next_state, done))

        # Sample batch if memory is full enough
        if len(self.memory) < self.batch_size:
            return

        batch = random.sample(self.memory, self.batch_size)
        states, actions, rewards, next_states, dones = zip(*batch)

        # Convert to tensors
        states = torch.FloatTensor(np.array(states)).to(self.device)
        actions = torch.LongTensor(actions).to(self.device)
        rewards = torch.FloatTensor(rewards).to(self.device)
        next_states = torch.FloatTensor(np.array(next_states)).to(self.device)
        dones = torch.BoolTensor(dones).to(self.device)

        # Current Q values
        current_features = self.feature_extractor(states)
        current_q_values = self.q_network(current_features).gather(1, actions.unsqueeze(1))

        # Next Q values from target network
        with torch.no_grad():
            next_features = self.feature_extractor(next_states)
            next_q_values = self.target_network(next_features).max(1)[0]
            target_q_values = rewards + (self.gamma * next_q_values * ~dones)

        # Compute loss and update
        loss = F.mse_loss(current_q_values.squeeze(), target_q_values)

        self.optimizer.zero_grad()
        loss.backward()
        self.optimizer.step()

        # Update epsilon
        self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)

        # Update target network periodically
        self.training_step += 1
        if self.training_step % 1000 == 0:
            self.target_network.load_state_dict(self.q_network.state_dict())

    def save(self, path):
        """Save model weights."""
        torch.save({
            'feature_extractor': self.feature_extractor.state_dict(),
            'q_network': self.q_network.state_dict(),
            'target_network': self.target_network.state_dict(),
            'optimizer': self.optimizer.state_dict(),
            'epsilon': self.epsilon,
            'training_step': self.training_step
        }, path)

    def load(self, path):
        """Load model weights."""
        checkpoint = torch.load(path, map_location=self.device)
        self.feature_extractor.load_state_dict(checkpoint['feature_extractor'])
        self.q_network.load_state_dict(checkpoint['q_network'])
        self.target_network.load_state_dict(checkpoint['target_network'])
        self.optimizer.load_state_dict(checkpoint['optimizer'])
        self.epsilon = checkpoint.get('epsilon', self.epsilon)
        self.training_step = checkpoint.get('training_step', 0)