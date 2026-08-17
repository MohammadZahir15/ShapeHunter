import pygame
import random
import math
from common import *


class Button:

    def __init__(
        self,
        rect,
        text,
        callback,
        font,
        *,
        base_color=(45, 80, 255),
        hover_color=(70, 105, 255),
        press_color=(30, 60, 220),
        disabled_color=(90, 90, 90),
        text_color=(255, 255, 255),
        shadow_color=(90, 125, 255),
        radius=18,
        shadow_offset=6
    ):

        self.rect = pygame.Rect(rect)

        self.callback = callback
        self.font = font

        self.base_color = base_color
        self.hover_color = hover_color
        self.press_color = press_color
        self.disabled_color = disabled_color

        self.text_color = text_color
        self.shadow_color = shadow_color

        self.radius = radius
        self.shadow_offset = shadow_offset

        self.hover = False
        self.pressed = False
        self.enabled = True

        self.scale = 1.0
        self.target_scale = 1.0

        self.alpha = 0
        self.target_alpha = 255

        self.current_color = base_color

        self.set_text(text)


    def set_text(self, text):

        self.text = text
        self.text_surface = self.font.render(text,True,self.text_color)


    def enable(self):
        self.enabled = True


    def disable(self):
        self.enabled = False


    def handle_event(self, event):

        if not self.enabled:
            return


        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and self.hover:
                self.pressed = True

        if event.type == pygame.MOUSEBUTTONUP:

            if event.button == 1:

                call = self.pressed

                self.pressed = False

                if call:
                    self.callback()

    def update(self,x,y):

        self.hover = self.rect.collidepoint((x,y))

        if self.enabled:

            if self.pressed:

                self.current_color = self.press_color
                self.target_scale = 0.97

            elif self.hover:

                self.current_color = self.hover_color
                self.target_scale = 1.05

            else:

                self.current_color = self.base_color
                self.target_scale = 1.0

            self.target_alpha = 255

        else:

            self.current_color = self.disabled_color
            self.target_scale = 1.0
            self.target_alpha = 120

        self.scale += (self.target_scale - self.scale) * 0.20
        self.alpha += (self.target_alpha - self.alpha) * 0.15


    def draw(self, screen):

        width = int(self.rect.width * self.scale)
        height = int(self.rect.height * self.scale)

        draw_rect = pygame.Rect(0, 0, width, height)
        draw_rect.center = self.rect.center

        radius = max(4, int(self.radius * self.scale))

        shadow = pygame.Surface((draw_rect.width, draw_rect.height),pygame.SRCALPHA)

        pygame.draw.rect(shadow,(*self.shadow_color, 90),shadow.get_rect(),border_radius=radius)

        screen.blit(shadow, (draw_rect.x,draw_rect.y + self.shadow_offset))

        button = pygame.Surface((draw_rect.width, draw_rect.height),pygame.SRCALPHA)

        pygame.draw.rect(button,(*self.current_color, int(self.alpha)),button.get_rect(), border_radius=radius)

        text_rect = self.text_surface.get_rect(center=button.get_rect().center)

        button.blit(self.text_surface,text_rect)

        screen.blit(button,draw_rect.topleft)

class Ripple:

    def __init__(
        self,
        x,
        y,
        color=WHITE,
        start_radius=1,
        max_radius=65,
        speed=8,
        width=3,
        alpha=255,
        fade_speed=12
    ):

        self.x = x
        self.y = y

        self.color = color

        self.radius = start_radius
        self.max_radius = max_radius

        self.speed = speed

        self.width = width

        self.alpha = alpha
        self.fade_speed = fade_speed

        self.alive = True


    def update(self):

        self.radius += self.speed

        self.alpha -= self.fade_speed

        if self.alpha <= 0 or self.radius >= self.max_radius:

            self.alive = False



    def draw(self, screen):

        if not self.alive:
            return

        size = self.max_radius * 2 + self.width * 2

        surface = pygame.Surface((size, size),pygame.SRCALPHA)

        pygame.draw.circle(surface , (*self.color,int(self.alpha)) ,(size // 2,size // 2) , int(self.radius) , self.width)

        screen.blit(surface,(self.x - size // 2 , self.y - size // 2))

class Cursor:
    def __init__(self):
        self.image_org=pygame.image.load('images/cursor.png')
        self.image = pygame.transform.scale(self.image_org ,(25,25))
        self.last_x, self.last_y= pygame.mouse.get_pos()
        self.virtual_x = self.last_x
        self.virtual_y = self.last_y
        self.speed = 1
        self.factor=1
        self.samples=0
        self.base_speed=0
        self.calibrate = False
        self.positions=[]
        self.ripples = []
        pygame.mouse.get_rel()

    def click(self):
        self.ripples.append(
            Ripple(
                self.virtual_x,
                self.virtual_y,
                color=YELLOW,
                start_radius=1,
                max_radius=66,
                speed=5,
                width=3
            )
        )


    def update(self,state):
        if pygame.event.get_grab():
            dx, dy = pygame.mouse.get_rel()

            if state==MAIN_GAME:
                if not self.calibrate:
                    distance=math.hypot(dx,dy)
                    if  distance> 0:
                        self.base_speed+=distance
                        self.samples += 1
                    
                    if self.samples >= 100:
                        self.base_speed = self.base_speed / self.samples
                        self.calibrate = True

                if self.calibrate:
                    current_speed = math.hypot(dx,dy)

                    if current_speed > self.base_speed:
                        self.factor = self.base_speed / current_speed
                    else:
                        self.factor=1


            dx *= self.factor
            dy *= self.factor
        else:
            x, y = pygame.mouse.get_pos()

            dx= x-self.last_x
            dy= y-self.last_y
        

        self.virtual_x += dx * self.speed
        self.virtual_y += dy * self.speed
        if not pygame.event.get_grab():
            self.last_x=self.virtual_x
            self.last_y= self.virtual_y

        self.virtual_x = max(0, min(SCREEN_WIDTH, self.virtual_x))
        self.virtual_y = max(0, min(SCREEN_HEIGHT, self.virtual_y))

        if len(self.positions)>20:
            self.positions.pop(0)
        self.positions.append((self.virtual_x,self.virtual_y))

        for ripple in self.ripples[:]:

            ripple.update()

            if not ripple.alive:

                self.ripples.remove(ripple)

    def draw_ripples(self,screen):
        for ripple in self.ripples:
            ripple.draw(screen)
        

    def jump(self):

        self.virtual_x += random.randint(-80, 80)
        self.virtual_y += random.randint(-80, 80)

        self.virtual_x = max(0, min(SCREEN_WIDTH, self.virtual_x))
        self.virtual_y = max(0, min(SCREEN_HEIGHT, self.virtual_y))

class Bar:

    def __init__(
        self,
        rect,
        max_value,
        color,
        background=(45, 45, 45),
        border=(220, 220, 220),
        radius=8
    ):

        self.rect = pygame.Rect(rect)

        self.max_value = max_value
        self.value = max_value

        self.color = color
        self.background = background
        self.border = border

        self.radius = radius

        self.display_value = self.value

    def set_value(self, value):

        self.value = max(0, min(value, self.max_value))



    def update(self):

        self.display_value += (self.value - self.display_value) * 0.15

    def draw(self, screen):

        pygame.draw.rect(screen, self.background,self.rect,border_radius=self.radius)

        percent = self.display_value / self.max_value

        fill = self.rect.copy()
        fill.width = int(self.rect.width * percent)

        pygame.draw.rect(screen,self.color,fill,border_radius=self.radius)

        pygame.draw.rect(screen,self.border,self.rect,2,border_radius=self.radius)

class ResultMenu:

    def __init__(self, screen, result, callback):

        self.screen = screen
        self.result = result

        self.font_title = pygame.font.Font(None, 70)
        self.font_winner = pygame.font.Font(None, 45)
        self.font_score = pygame.font.Font(None, 35)

        self.title = self.font_title.render("GAME IS OVER", True, RED )

        self.title_rect = self.title.get_rect(center=(SCREEN_WIDTH//2,70))

        self.back_btn = Button( (SCREEN_WIDTH//2-125,SCREEN_HEIGHT-110,250,60 ),

            "Back To Lobby",
            callback,
            self.font_score
        )



    def update(self, cursor_x, cursor_y):

        self.back_btn.update(cursor_x,cursor_y)



    def handle_event(self,event):

        self.back_btn.handle_event(event)



    def draw(self):

        self.screen.fill(BLACK)

        self.screen.blit(self.title,self.title_rect)

        winner=self.font_winner.render(f"Winner : {self.result['winner']}",True,YELLOW )

        self.screen.blit(winner,winner.get_rect(center=(SCREEN_WIDTH//2,140) ))

        start_y=220

        for i,(name,score) in enumerate( self.result["results"],start=1):

            if i==1:
                color=(255,215,0)
            elif i==2:
                color=(210,210,210)
            elif i==3:
                color=(205,127,50)
            else:
                color=WHITE

            text=self.font_score.render( f"{i}. {name:<15} {score}",True,color)

            self.screen.blit(text,(120,start_y))

            start_y+=45

        self.back_btn.draw(self.screen)