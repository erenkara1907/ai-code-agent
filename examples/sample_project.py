"""
Sample Python project for demonstrating AI Code Agent capabilities.

This file contains various code patterns, issues, and structures
that can be used to test and demonstrate the code analysis features.
"""

import json
import requests  # This would normally be in requirements.txt
from typing import Dict
import logging


# Global variable (potential code smell)
GLOBAL_CONFIG = {"debug": True, "timeout": 30}


class UserManager:
    """
    User management class with various code patterns for testing.
    
    This class demonstrates different coding patterns that the AI agent
    can analyze and provide feedback on.
    """
    
    def __init__(self, database_url: str):
        """Initialize UserManager with database URL."""
        self.database_url = database_url
        self.users = []  # In-memory storage for demo
        self.logger = logging.getLogger(__name__)
    
    def add_user(self, username, email, age=None):  # Missing type hints
        """Add a new user to the system."""
        # TODO: Add input validation
        # FIXME: This method is too long and does too many things
        
        if not username or not email:
            print("Invalid user data")  # Should use logging
            return False
        
        # Long line that exceeds recommended length (should be flagged by code analysis)
        user_data = {"username": username, "email": email, "age": age, "created_at": "2024-01-01", "status": "active", "permissions": ["read", "write"]}
        
        # Duplicate code - should be extracted to method
        for user in self.users:
            if user["username"] == username:
                print(f"User {username} already exists")
                return False
        
        self.users.append(user_data)
        return True
    
    def get_user(self, username):
        """Get user by username."""
        # Duplicate code - should be extracted to method
        for user in self.users:
            if user["username"] == username:
                return user
        return None
    
    def update_user(self, username, **kwargs):
        """Update user information."""
        user = self.get_user(username)
        if user:
            user.update(kwargs)
            return True
        return False
    
    def delete_user(self, username):
        """Delete user by username."""
        # Potential issue: modifying list while iterating
        for i, user in enumerate(self.users):
            if user["username"] == username:
                del self.users[i]
                return True
        return False
    
    def get_all_users(self):
        """Return all users."""
        return self.users
    
    # Method with bare except clause (code smell)
    def save_to_file(self, filename: str) -> bool:
        """Save users to JSON file."""
        try:
            with open(filename, 'w') as f:
                json.dump(self.users, f)
            return True
        except (IOError, OSError) as e:  # Fixed: specify exception type
            print(f"Error saving file: {e}")
            return False
    
    # Method without docstring
    def load_from_file(self, filename: str):
        try:
            with open(filename, 'r') as f:
                self.users = json.load(f)
                return True
        except FileNotFoundError:
            self.logger.error(f"File {filename} not found")
            return False
        except json.JSONDecodeError:
            self.logger.error(f"Invalid JSON in {filename}")
            return False


# Function with multiple responsibilities (code smell)
def process_user_data_and_send_email(user_data: Dict, email_config: Dict):
    """Process user data and send welcome email."""
    # Data processing
    processed_data = {}
    for key, value in user_data.items():
        if isinstance(value, str):
            processed_data[key] = value.strip().lower()
        else:
            processed_data[key] = value
    
    # Email sending (should be separate function)
    email_body = f"Welcome {processed_data['username']}!"
    
    # Hardcoded values (should be configurable)
    response = requests.post(
        "https://api.mailservice.com/send",
        json={
            "to": processed_data["email"],
            "subject": "Welcome!",
            "body": email_body
        },
        timeout=5  # Should use GLOBAL_CONFIG
    )
    
    return response.status_code == 200


# Utility function with potential improvements
def validate_email(email):
    """Basic email validation."""
    # Oversimplified validation (should use proper regex)
    return "@" in email and "." in email


# Function with magic numbers
def calculate_user_score(user_data):
    """Calculate user engagement score."""
    score = 0
    
    # Magic numbers - should be constants
    if user_data.get("age", 0) > 18:
        score += 10
    
    if len(user_data.get("username", "")) > 5:
        score += 5
    
    if user_data.get("email_verified"):
        score += 20
    
    return score


# Main execution block
if __name__ == "__main__":
    # Example usage with various issues
    manager = UserManager("sqlite:///users.db")
    
    # Adding sample users
    manager.add_user("john_doe", "john@example.com", 25)
    manager.add_user("jane_smith", "jane@example.com")  # Missing age
    
    # Display all users
    users = manager.get_all_users()
    print(f"Total users: {len(users)}")
    
    # Save to file
    if manager.save_to_file("users.json"):
        print("Users saved successfully")
    
    # Process first user
    if users:
        first_user = users[0]
        email_config = {"smtp_server": "localhost", "port": 587}
        
        # This function has issues that should be detected
        result = process_user_data_and_send_email(first_user, email_config)
        print(f"Email sent: {result}")
        
        # Calculate score
        score = calculate_user_score(first_user)
        print(f"User score: {score}")