from common import *
import time
import random
import pygame


class Shape_circle(pygame.sprite.Sprite):
    def __init__(self, shape_id: int, pos: tuple, duration: float ,score:int=0):
        super().__init__()
        self.id = shape_id
        self.duration = duration  # seconds to live
        self.spawn_time = time.time()
        self.name = SHAPE_CIRCLE
        self.score = score  
        try:
            self.image = pygame.image.load(f"images/{self.score}.png")
            self.image = pygame.transform.scale(self.image ,(SHAPE_RADIUS,SHAPE_RADIUS))
        except:
            self.image=pygame.Surface((SHAPE_RADIUS,SHAPE_RADIUS))
            self.image.fill(WHITE)
        self.rect= self.image.get_rect()
        self.rect.center=pos

    def __getstate__(self):
        state=self.__dict__.copy()
        del state["image"]
        return state
    
    def __setstate__(self,state):
        self.__dict__.update(state)
        pygame.sprite.Sprite.__init__(self)
        if self.name== SHAPE_CIRCLE:
            self.image = pygame.image.load(f"images/{self.score}.png")
        if self.name== SHAPE_SHIELD:
            self.image = pygame.image.load(f"images/shield.png")
        if self.name== SHAPE_ICE:
            self.image = pygame.image.load(f"images/ice.png")
        self.image = pygame.transform.scale(self.image ,(SHAPE_RADIUS,SHAPE_RADIUS))
        
        

    def is_expired(self) -> bool:
        return time.time() - self.spawn_time > self.duration

    
class Shield(Shape_circle):
    def __init__(self, shape_id, pos, duration):
        super().__init__(shape_id,pos, duration,score=0)
        self.name=SHAPE_SHIELD
        self.image = pygame.image.load(f"images/shield.png")
        self.image = pygame.transform.scale(self.image ,(SHAPE_RADIUS,SHAPE_RADIUS))
        
class Ice(Shape_circle):
    def __init__(self, shape_id, pos, duration):
        super().__init__(shape_id, pos, duration,score=0)
        self.name=SHAPE_ICE
        self.image = pygame.image.load(f"images/ice.png")
        self.image = pygame.transform.scale(self.image ,(SHAPE_RADIUS,SHAPE_RADIUS))
    
class Illusion(Shape_circle):
    def __init__(self, shape_id, pos, duration):
        super().__init__(shape_id, pos, duration,score=0)
        self.name=SHAPE_ILLUSION
        self.fake_score=random.choice(SCORES)
        self.image = pygame.image.load(f"images/{self.fake_score}.png")
        self.image = pygame.transform.scale(self.image ,(SHAPE_RADIUS,SHAPE_RADIUS))

def Random_Illusion(shape_id,filled_spaces):
    pos=random.choice(list(all_spaces-filled_spaces))
    duration = random.uniform(4, 6)
    return Illusion( shape_id, pos, duration )

def Random_shape(shape_id ,filled_spaces):
    pos=random.choice(list(all_spaces-filled_spaces))
    duration = random.uniform(4, 6)
    rand = random.random()
    if rand>0.15:
        return Shape_circle( shape_id, pos, duration ,score= random.choice(SCORES) )
    elif rand>0.08:
        return Ice( shape_id, pos, duration  )
    else:
        return Shield( shape_id, pos, duration  )
    
pygame.init()


