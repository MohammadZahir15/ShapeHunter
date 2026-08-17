from common import *
import time

class Player:
    def __init__(self, player_id: int):
        self.id = player_id
        self.name =f"Player_{player_id}"
        self.score = 0
        self.stamina = 100  # 0-100
        self.stress = 0     # 0-100
        self.has_shield = False
        self.shield_end_time = 0.0
        self.is_frozen = False
        self.freeze_end_time = 0.0
        self.last_activity_time = 0
        self.last_decrease_stress=0
        self.is_waiting=False
        self.game = None
        # For stress effects
        self.stress_effects = {
            'slow_mouse': False,
            'jumpy_mouse': False,
            'mouse_trail': False,
            'see_illusions': False,
            'see_more_illusions': False
        }
        self.stamina_effects = {
            'double': False,
            'dark': False,
            'hidden_shape': False,
            'can_not_play': False,
        }

    def increase_stamina(self):
        if time.time() - self.last_activity_time >= 2.0:
            self.stamina = min(100, self.stamina + STAMINA_REGEN_RATE)
            self.last_activity_time = time.time()
            self.update_stamina_effects()

    def handle_clicked(self, shape_score: int = 0, clicked_empty: bool = False):
        rate=2 if self.stamina_effects['double'] else 1
        #decrease stamina
        self.last_activity_time = time.time()
        self.stamina=max(0 ,self.stamina-5)

        if clicked_empty:
            self.stress = min(100, self.stress + 5)
        elif shape_score == 0:#shield and ice
            pass
        elif shape_score >= 3:#high
            self.score+=shape_score*rate
            self.stress = max(0, self.stress - 5)
        elif shape_score > 0:# low
            self.score+=shape_score*rate
            self.stress = min(100, self.stress + 10)  
        else:  #negative
            self.stress = min(100, self.stress + 30)
            if not self.has_shield:
                self.score+=shape_score/rate
    
        self.update_stress_effect()
        self.update_stamina_effects()

    def decrease_stress(self):
        if self.stamina_effects['double'] :
            if time.time() - self.last_decrease_stress >= 2.0:
                self.last_decrease_stress = time.time()
                self.stress = max(0, self.stress - STRESS_DECREASE_RATE)
                self.update_stress_effect()


    def update_stress_effect(self):
        self.stress_effects['slow_mouse'] = (self.stress > 10)#boolean
        self.stress_effects['jumpy_mouse'] = (self.stress > 30)
        self.stress_effects['mouse_trail'] = (self.stress > 50)
        self.stress_effects['see_illusions'] = (self.stress > 50)  
        self.stress_effects['see_more_illusions'] = (self.stress > 70)
    
    def update_stamina_effects(self):
        self.stamina_effects['can_not_play'] = ( self.stamina <= 10)#boolean
        self.stamina_effects['hidden_shape'] = (self.stamina <= 40)
        self.stamina_effects['dark'] = (self.stamina <= 60)
        self.stamina_effects['double'] = (self.stamina > 90)  
       
    def apply_freeze(self):
        self.is_frozen = True
        self.freeze_end_time =max( time.time() + ICE_DURATION,self.freeze_end_time+ICE_DURATION)

    def apply_shield(self):
        self.has_shield = True
        self.shield_end_time =max( time.time() + SHIELD_DURATION,self.shield_end_time+SHIELD_DURATION)

    def end_effects(self):
        now = time.time()
        if now > self.shield_end_time:
            self.has_shield = False
        if now > self.freeze_end_time:
            self.is_frozen = False

    def reset(self):
        self.game=None
        self.score = 0
        self.stamina = 100
        self.stress = 0

        self.has_shield = False
        self.shield_end_time = 0

        self.is_frozen = False
        self.freeze_end_time = 0

        self.last_activity_time = time.time()
        self.last_decrease_stress = time.time()

        for key in self.stress_effects:
            self.stress_effects[key] = False

        for key in self.stamina_effects:
            self.stamina_effects[key] = False


