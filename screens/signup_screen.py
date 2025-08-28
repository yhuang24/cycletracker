"""
Signup screen for CycleTracker
"""

from kivy.uix.screenmanager import Screen
from kivy.lang import Builder
from kivy.properties import ObjectProperty
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.metrics import dp

# Import database
from models.database import db_manager

Builder.load_string('''
<SignupScreen>:
    username: username
    email: email
    password: password
    confirm_password: confirm_password
    BoxLayout:
        orientation: 'vertical'
        padding: dp(20)
        spacing: dp(15)
        
        Label:
            text: 'Create Account'
            font_size: '24sp'
            size_hint_y: None
            height: dp(50)
            color: 0.8, 0.2, 0.6, 1  # Pink color
            
        TextInput:
            id: username
            hint_text: 'Username'
            multiline: False
            size_hint_y: None
            height: dp(40)
            
        TextInput:
            id: email
            hint_text: 'Email'
            multiline: False
            size_hint_y: None
            height: dp(40)
            
        TextInput:
            id: password
            hint_text: 'Password'
            password: True
            multiline: False
            size_hint_y: None
            height: dp(40)
            
        TextInput:
            id: confirm_password
            hint_text: 'Confirm Password'
            password: True
            multiline: False
            size_hint_y: None
            height: dp(40)
            
        Button:
            text: 'Sign Up'
            size_hint_y: None
            height: dp(50)
            background_color: 0.8, 0.2, 0.6, 1  # Pink color
            on_press: root.signup()
            
        Button:
            text: 'Back to Login'
            size_hint_y: None
            height: dp(50)
            background_color: 0.5, 0.5, 0.5, 1  # Gray color
            on_press: root.manager.current = 'login'
''')

class SignupScreen(Screen):
    username = ObjectProperty(None)
    email = ObjectProperty(None)
    password = ObjectProperty(None)
    confirm_password = ObjectProperty(None)
    
    def signup(self):
        """Handle signup process"""
        username = self.username.text
        email = self.email.text
        password = self.password.text
        confirm_password = self.confirm_password.text
        
        # Validation
        if not username or not email or not password:
            self.show_popup("Please fill in all fields")
            return
            
        if password != confirm_password:
            self.show_popup("Passwords do not match")
            return
            
        if len(password) < 6:
            self.show_popup("Password must be at least 6 characters")
            return
        
        # Simple password hashing (in production, use proper hashing)
        import hashlib
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        # Add user to database
        user_id = db_manager.add_user(username, email, password_hash)
        
        if user_id:
            self.show_popup("Account created successfully! Please login.")
            # Clear fields
            self.username.text = ""
            self.email.text = ""
            self.password.text = ""
            self.confirm_password.text = ""
            # Go to login screen
            self.manager.current = 'login'
        else:
            self.show_popup("Username or email already exists")
    
    def show_popup(self, message):
        """Show message popup"""
        popup = Popup(
            title='Message' if "successfully" in message else 'Error',
            content=Label(text=message),
            size_hint=(0.8, 0.3)
        )
        popup.open()