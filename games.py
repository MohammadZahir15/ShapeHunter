import Shape
from common import *
import pygame
import player
import time,threading


class Game():
    def __init__(self, game_id, players=None, shapes=None, duration=GAME_DURATION):

        self.players:list[player.Player] = players if players is not None else []
        self.shapes:list[Shape.Shape_circle] = shapes if shapes is not None else []
        self.duration=duration
        self.time=duration
        self.start_time=time.time()
        self.game_over = False
        self.winner = None
        self.results = []
        self.id=game_id
        self.last_spawn=0
        self.started = False
        self.host = None
        self.result_sent=False
        self.filled_spaces=set()
        

    def logic(self):
        #spawn
        if len(self.shapes)<=15 and (pygame.time.get_ticks() -self.last_spawn >= 500):
            shape_id=self.shapes[-1].id+1 if len(self.shapes)>0 else 1
            shape=Shape.Random_shape(shape_id ,self.filled_spaces)
            self.shapes.append(shape)
            self.last_spawn=pygame.time.get_ticks()

        self.filled_spaces.clear()
        for shape in self.shapes[:]:
            if shape.is_expired():
                self.shapes.remove(shape)
            else:
                self.filled_spaces.add(shape.rect.center)

        for p in self.players:
            if not p.is_frozen:
                p.increase_stamina()
                
                p.decrease_stress()
            p.end_effects()

        elapsed = time.time() - self.start_time
        self.time = max(0, self.duration - elapsed)

        if self.time <= 0 and not self.game_over:

            self.game_over = True
            self.results = sorted(self.players,key=lambda p: p.score,reverse=True)

            if len(self.results) > 0:
                self.winner = self.results[0]
        
    def set_time(self):
        self.start_time=time.time()
        

