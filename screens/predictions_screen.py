"""
Predictions screen for CycleTracker
"""

from kivy.uix.screenmanager import Screen
from kivy.lang import Builder
from kivy.properties import ObjectProperty
from kivy.metrics import dp
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from datetime import datetime

# Import database and predictor
from models.database import db_manager
from models.predictor import CyclePredictor

Builder.load_string('''
<PredictionsScreen>:
    app: app
    ScrollView:
        BoxLayout:
            orientation: 'vertical'
            padding: dp(10)
            spacing: dp(10)
            size_hint_y: None
            height: dp(1000)  # Adjust as needed
            
            Label:
                text: 'Cycle Predictions'
                font_size: '20sp'
                size_hint_y: None
                height: dp(50)
                color: 0.8, 0.2, 0.6, 1  # Pink color
                
            BoxLayout:
                orientation: 'vertical'
                spacing: dp(15)
                id: predictions_container
                
            BoxLayout:
                orientation: 'vertical'
                spacing: dp(10)
                Label:
                    text: 'Health Insights'
                    font_size: '18sp'
                    size_hint_y: None
                    height: dp(40)
                    color: 0.2, 0.6, 0.8, 1  # Blue color
                    
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(5)
                    id: insights_container
            
            Button:
                text: 'Back'
                size_hint_y: None
                height: dp(50)
                on_press: root.manager.current = 'main'
''')

class PredictionsScreen(Screen):
    app = ObjectProperty(None)
    
    def on_enter(self):
        """Load predictions when screen is displayed"""
        self.load_predictions()
    
    def load_predictions(self):
        """Load and display predictions"""
        # Clear existing content
        self.ids.predictions_container.clear_widgets()
        self.ids.insights_container.clear_widgets()
        
        if not hasattr(self.app, 'user_id'):
            self.show_popup("Please login first")
            return
            
        # Get user's cycle data
        cycles = db_manager.get_user_cycles(self.app.user_id)
        
        if len(cycles) < 3:
            self.ids.predictions_container.add_widget(Label(
                text="You need to log at least 3 cycles to get predictions.",
                halign='center',
                text_size=(self.width - dp(20), None)
            ))
            return
        
        # Create predictor
        predictor = CyclePredictor(cycles)
        
        # Get predictions
        predictions = predictor.predict_next_cycles(12)
        
        # Display predictions
        for i, pred in enumerate(predictions, 1):
            pred_box = BoxLayout(
                orientation='vertical',
                spacing=dp(5),
                padding=(dp(10), dp(5))
            )
            
            # Add cycle header
            pred_box.add_widget(Label(
                text=f'Cycle {i}',
                bold=True,
                size_hint_y=None,
                height=dp(30)
            ))
            
            # Add cycle details
            details = [
                f"Period: {pred['period_start'].strftime('%b %d, %Y')} to {pred['period_end'].strftime('%b %d, %Y')}",
                f"Ovulation: {pred['ovulation_date'].strftime('%b %d, %Y')}",
                f"Fertility Window: {pred['fertility_start'].strftime('%b %d')} - {pred['fertility_end'].strftime('%b %d')}",
                f"Cycle Length: {pred['cycle_length']} days",
                f"Confidence: {pred['confidence']}%"
            ]
            
            for detail in details:
                pred_box.add_widget(Label(
                    text=detail,
                    halign='left',
                    text_size=(self.width - dp(40), None),
                    size_hint_y=None,
                    height=dp(25)
                ))
            
            self.ids.predictions_container.add_widget(pred_box)
        
        # Get and display health insights
        insights = predictor.get_health_insights()
        for insight in insights:
            self.ids.insights_container.add_widget(Label(
                text=f"• {insight}",
                halign='left',
                text_size=(self.width - dp(40), None),
                size_hint_y=None,
                height=dp(30)
            ))
    
    def show_popup(self, message):
        """Show message popup"""
        popup = Popup(
            title='Message',
            content=Label(text=message),
            size_hint=(0.8, 0.3)
        )
        popup.open()