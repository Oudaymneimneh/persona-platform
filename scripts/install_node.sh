#!/bin/bash
# Quick Node.js installer for macOS

if which brew &> /dev/null; then
    echo "Installing Node.js via Homebrew..."
    brew install node
    echo "✓ Node.js installed"
    echo "Verify: node --version && npm --version"
else
    echo "Homebrew not found. Installing Homebrew first..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
    brew install node
fi

