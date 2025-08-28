"""
Login screen for CycleTracker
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
<LoginScreen>:
    username: username
    password: password
    BoxLayout:
        orientation: 'vertical'
        padding: dp(20)
        spacing: dp(15)
        
        Label:
            text: 'CycleTracker'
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
            id: password
            hint_text: 'Password'
            password: True
            multiline: False
            size_hint_y: None
            height: dp(40)
            
        Button:
            text: 'Login'
            size_hint_y: None
            height: dp(50)
            background_color: 0.8, 0.2, 0.6, 1  # Pink color
            on_press: root.login()
            
        Button:
            text: 'Sign Up'
            size_hint_y: None
            height: dp(50)
            background_color: 0.5, 0.5, 0.5, 1  # Gray color
            on_press: root.manager.current = 'signup'
''')

class LoginScreen(Screen):
    username = ObjectProperty(None)
    password = ObjectProperty(None)
    
    def login(self):
        """Handle login process"""
        username = self.username.text
        password = self.password.text
        
        if not username or not password:
            self.show_popup("Please enter both username and password")
            return
        
        # Simple password hashing (in production, use proper hashing)
        import hashlib
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        # Check credentials
        user = db_manager.get_user_by_credentials(username, password_hash)
        
        if user:
            # Store user data in app
            app = self.manager.get_screen('main').app
            app.user_id = user[0]
            app.username = user[1]
            app.email = user[2]
            app.subscription_type = user[3]
            app.subscription_expiry = user[4]
            
            # Navigate to main screen
            self.manager.current = 'main'
        else:
            self.show_popup("Invalid username or password")
    
    def show_popup(self, message):
        """Show error message popup"""
        popup = Popup(
            title='Error',
            content=Label(text=message),
            size_hint=(0.8, 0.3)
        )
        popup.open()