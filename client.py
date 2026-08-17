import socket
import threading
import pickle
from common import *
import pygame
import player
import Shape 
import games
import queue 
import random
from ui_class import Cursor ,Button,Bar,ResultMenu


class GameState():
    def __init__(self):
        self.state=MENU
        self.running=True
        self.hidden_shape:list[Shape.Shape_circle]=[]
        self.all_shapes=pygame.sprite.Group()
        self.illusion_shape=pygame.sprite.Group()
        self.screen=pygame.display.set_mode((SCREEN_WIDTH,SCREEN_HEIGHT))
        self.cursor=Cursor()

        #dark
        self.dark_surf=pygame.Surface((SCREEN_WIDTH , SCREEN_HEIGHT - BARS_HEIGHT ))
        self.dark_surf.fill(BLACK)

        self.blue_surf=pygame.Surface((SCREEN_WIDTH , SCREEN_HEIGHT ))
        self.blue_surf.fill(BLUE)

        self.last_jumpy_mouse=0.0
        self.last_spawn_illusion=0.0
        self.last_game_state=0.0
        self.btns=[]
        self.staminas=[]
        self.stresses=[]
        self.text_names=[]
        self.text_scores=[]
        self.text_bars=[]

        self.result_btn = None
        self.font_result = pygame.font.Font(None, 45)
        self.font_score = pygame.font.Font(None, 30)
        self.result_menu = None

    def start_game(self):
        pygame.event.set_grab(True)
        self.state=MAIN_GAME

        self.all_shapes=pygame.sprite.Group()
        self.illusion_shape=pygame.sprite.Group()

        self.last_jumpy_mouse=0.0
        self.last_spawn_illusion=0.0
        self.last_game_state=0.0

        self.staminas=[]
        self.stresses=[]
        self.texts=[]
        self.texts_rects=[]
        self.font2=pygame.font.Font(None,30)
        text_time=self.font2.render(f'time: {pf.game.time}',True,WHITE)
        self.text_rect_time = text_time.get_rect(topleft=(200,0))
        self.font=pygame.font.Font(None,17)
        gap=40
        for i, p in enumerate(pf.game.players):

            text_name=self.font.render(f'{p.name}',True,WHITE)
            text_score=self.font.render(f'score: {p.score}',True,WHITE)
            text_stamina=self.font.render('STA ',True,WHITE)
            text_stress=self.font.render('STR ',True,WHITE)
            stamina=Bar((gap*(i+1)+100*i,100,100,20),100,GREEN)
            stress=Bar(((gap*(i+1)+100*i,130,100,20)),100,RED)

            text_rect = text_name.get_rect(topleft=(stamina.rect.topleft[0]-25,stamina.rect.topleft[1]-30))
            self.texts_rects.append(text_rect)

            text_rect = text_score.get_rect(topleft=(stamina.rect.center[0]+10,stamina.rect.center[1]-40))
            self.texts_rects.append(text_rect)

            text_rect = text_stamina.get_rect(topleft=(stamina.rect.topleft[0]-30,stamina.rect.topleft[1]))
            self.texts_rects.append(text_rect)

            text_rect = text_stress.get_rect(topleft=(stress.rect.topleft[0]-30,stress.rect.topleft[1]))
            self.texts_rects.append(text_rect)

            self.staminas.append(stamina)
            self.stresses.append(stress)
            self.texts.append(text_name)
            self.texts.append(text_score)
            self.texts.append(text_stamina)
            self.texts.append(text_stress)
            

    

    def menu(self):
        if len(self.btns)==0:
            pygame.event.set_grab(False)
            
            font_menu=pygame.font.Font(None,40)
            gap =SCREEN_HEIGHT//10
            btn_create_lobby=Button((SCREEN_WIDTH//3,gap ,SCREEN_WIDTH//3,SCREEN_HEIGHT//8),'Create lobby', self.create_game, font_menu)
            btn_join_lobby=Button((SCREEN_WIDTH//3,gap*2+SCREEN_HEIGHT//8 ,SCREEN_WIDTH//3,SCREEN_HEIGHT//8),'Join lobby', self.join_game, font_menu)
            btn_replay=Button((SCREEN_WIDTH//3,gap*3+(SCREEN_HEIGHT//8)*2 ,SCREEN_WIDTH//3,SCREEN_HEIGHT//8),'Replay', self.replay, font_menu)
            btn_quit=Button((SCREEN_WIDTH//3,gap*4+(SCREEN_HEIGHT//8)*3 ,SCREEN_WIDTH//3,SCREEN_HEIGHT//8),'Quit', self.quit, font_menu)

            self.btns.append(btn_create_lobby)
            self.btns.append(btn_join_lobby)
            self.btns.append(btn_replay)
            self.btns.append(btn_quit)

        self.cursor.update(self.state)

        self.screen.fill(BLACK)

        for event in pygame.event.get(): 
            for btn in self.btns:
                btn.handle_event(event)
                
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button==1:
                    self.cursor.click()    
        for btn in self.btns:        
            btn.update(self.cursor.virtual_x,self.cursor.virtual_y)
            btn.draw(self.screen)
  
        self.cursor.draw_ripples(self.screen)
        self.screen.blit(self.cursor.image,(self.cursor.virtual_x , self.cursor.virtual_y))

        pygame.display.flip()

    def result(self):
        self.result_menu.update(self.cursor.virtual_x,self.cursor.virtual_y)
        for event in pygame.event.get():
            self.result_menu.handle_event(event)
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button==1:
                    self.cursor.click()

        self.cursor.update(self.state)
        
        self.screen.fill(BLACK)
        if self.result_menu is not None:
            self.result_menu.draw()
        self.cursor.draw_ripples(self.screen)
        self.screen.blit(self.cursor.image,(self.cursor.virtual_x , self.cursor.virtual_y))
        
        pygame.display.flip()

    def back_to_lobby(self):
        pygame.event.set_grab(False)
        pf.message.put({'msg_type':MSG_SET_DEFAULT})
        pf.result = None
        self.btns.clear()
        self.state = MENU
        self.result_menu = None
        
    def quit(self):

        self.running=False
        pygame.event.set_grab(False)
        pf.message.put({ 'msg_type':DISCONNECT})

    def create_game(self):
        pf.message.put({"msg_type": MSG_CREATE_GAME})
        self.state = MSG_WAITING
        

    def join_game(self):
        pf.message.put({"msg_type": MSG_JOIN_GAME})
        


    def waiting(self):
        self.screen.fill(BLACK)
        font=pygame.font.Font(None,40)
        txt = font.render( "Waiting for another player...", True,WHITE)

        rect = txt.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))

        self.screen.blit(txt, rect)
        
        pygame.display.flip()


    def replay(self):
        pass

    def main_game(self):
        

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.back_to_lobby()

            if event.type == pygame.KEYDOWN:
                if event.key ==pygame.K_ESCAPE:
                    self.back_to_lobby()
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button==1:
                    self.cursor.click()
                    if not pf.p.stamina_effects['can_not_play']:
                        if not pf.p.is_frozen:
                            id=0
                            score=0
                            clicked_empty= True
                            for shape in self.all_shapes:
                                if shape.rect.collidepoint((self.cursor.virtual_x ,self.cursor.virtual_y)):
                                    clicked_empty= False
                                    score=shape.score
                                    id=shape.id

                            for shape in self.illusion_shape:
                                if shape.rect.collidepoint((self.cursor.virtual_x ,self.cursor.virtual_y)):
                                    self.illusion_shape.remove(shape)
                                    shape.kill()

                            pf.message.put({"msg_type": MSG_CLICK ,
                            "shape_id":id,
                            "score":score ,
                            "clicked_empty":clicked_empty
                            })

        if pygame.time.get_ticks() - self.last_game_state >= 50:
            pf.message.put({"msg_type":MSG_GAME_STATE })  
            self.last_game_state=pygame.time.get_ticks()

        

        if pf.p.stress_effects['slow_mouse']:
            self.cursor.speed=0.85
        else:
            self.cursor.speed=1
        if pf.p.stress_effects['mouse_trail']:
            self.cursor.speed=0.6
        
        if not pf.p.is_frozen:
            self.cursor.update(self.state)
            if pf.p.stress_effects['jumpy_mouse']:
                if pygame.time.get_ticks()-self.last_jumpy_mouse>=3000:
                    self.cursor.jump()
                    self.last_jumpy_mouse=pygame.time.get_ticks()

        self.all_shapes.empty()
        self.all_shapes.add(pf.game.shapes)
        if pf.p.stamina_effects['hidden_shape']:

            for shape in self.all_shapes:
                if len(self.hidden_shape)<=5:
                    if random.random()<=0.3:
                        self.hidden_shape.append(shape)

            for shape in self.hidden_shape.copy():
                if  shape in self.all_shapes:
                    self.all_shapes.remove(shape)
                else:
                    self.hidden_shape.remove(shape)

        else:
            self.hidden_shape.clear()

        if pf.p.stress_effects['see_illusions']:
            rate=1
            if pf.p.stress_effects['see_more_illusions']:
                rate=2

            if (pygame.time.get_ticks() -self.last_spawn_illusion >= 3000/rate):
                illusion=Shape.Random_Illusion(-1,pf.game.filled_spaces)
                self.illusion_shape.add(illusion)
                self.last_spawn_illusion=pygame.time.get_ticks()

        for shape in self.illusion_shape.copy():
            if shape.is_expired():
                self.illusion_shape.remove(shape)

        self.screen.fill(BLACK)

        text_time=self.font2.render(f'time: {pf.game.time}',True,WHITE)
        self.screen.blit(text_time,self.text_rect_time)

        #draw bars 
        
        for stamina, stress, p in zip(self.staminas,self.stresses,pf.game.players):

            stamina.set_value(p.stamina)
            stress.set_value(p.stress)

            stamina.update()
            stress.update()

            stamina.draw(self.screen)
            stress.draw(self.screen)

            for i in range(len(self.texts)):
                if i%4==1:
                    self.texts[i]=self.font.render(f'score: {pf.game.players[i//4].score}',True,WHITE)
                self.screen.blit(self.texts[i],self.texts_rects[i])


        self.illusion_shape.draw(self.screen)
        self.all_shapes.draw(self.screen)
        self.cursor.draw_ripples(self.screen)
        if pf.p.stress_effects['mouse_trail']:
            for i in range(len(self.cursor.positions)):
                self.cursor.image = pygame.transform.scale(self.cursor.image_org ,(25+(-len(self.cursor.positions)+i+1),25+(-len(self.cursor.positions)+i+1)))
                self.cursor.image.set_alpha(15*(i+1))
                self.screen.blit(self.cursor.image , self.cursor.positions[i])
        else:
            self.screen.blit(self.cursor.image,(self.cursor.virtual_x , self.cursor.virtual_y))

        if pf.p.is_frozen:
            self.blue_surf.fill(BLUE)
            self.blue_surf.set_alpha(30)
            self.screen.blit(self.blue_surf,(0,0))

        self.dark_surf.fill(BLACK)
        alpha=max(0 , int((60-pf.p.stamina)*4))
        self.dark_surf.set_alpha(alpha)
        self.screen.blit(self.dark_surf,(0,200))


        
        if pf.result is not None and self.state != RESULT:
            
            if self.result_menu is None:
              
                self.result_menu = ResultMenu(self.screen, pf.result, self.back_to_lobby)
               
            self.state = RESULT

            

            
            
        
        pygame.display.flip()
 

class PlatForm():
    def __init__(self):
        self.game_state=GameState()
        self.message=queue.Queue()
        self.game=games.Game(0)
        self.p:player.Player=player.Player(0)
        self.result = None
        self.result_menu = None
        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.client.connect((HOST, PORT))

        self.connected = True

    def send_loop(self):

        while self.connected:

            msg = self.message.get()

            self.client.sendall(pickle.dumps(msg))

            if msg["msg_type"] == DISCONNECT:
                self.connected = False
                try:
                    self.client.shutdown(socket.SHUT_RDWR)
                except:
                    pass

                self.client.close()

                break

      
    def recv_loop(self):

        while self.connected:

            try:

                data = pickle.loads(self.client.recv(1024 * 10))

            except:
                break

            

            if isinstance(data, dict):

                msg_type = data["msg_type"]

                if msg_type == MSG_WAITING:

                    self.game_state.state = MSG_WAITING

                
                elif msg_type == MSG_START_GAME:

                    self.game = data["game"]

                    my_id = data["player_id"]

                    for pl in self.game.players:
                        if pl.id == my_id:
                            self.p = pl
                            break

                    self.game_state.start_game()
                    
                
                elif msg_type == MSG_GAME_OVER:

                    self.result = data

                elif msg_type == MSG_GAME_STATE:

                    self.game = data["game"]

                    for pl in self.game.players:
                        if pl.id == self.p.id:
                            self.p = pl
                            break

                elif msg_type == MSG_ERROR:

                    print("No waiting lobby.")
        


    def game_loop(self):
        pygame.init()
        clock=pygame.time.Clock()
        
        
        pygame.mouse.set_visible(False)

        
        pygame.event.set_grab(False)


        #loop
        while self.game_state.running :
            if self.game_state.state==MAIN_GAME:
                self.game_state.main_game()

            if self.game_state.state==MENU:
                self.game_state.menu()

            if self.game_state.state==RESULT:
                self.game_state.result()

            if self.game_state.state == MSG_WAITING:
                self.game_state.waiting()
   
                
            
            clock.tick(120)
        pygame.display.quit()

pf=PlatForm()
send_thread = threading.Thread(target=pf.send_loop, daemon=True)
recv_thread = threading.Thread(target=pf.recv_loop, daemon=True)
send_thread.start()
recv_thread.start()
pf.game_loop()

pygame.quit()