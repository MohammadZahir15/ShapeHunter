import socket
import threading
import pickle
from common import *
import player
import games


game_list = {}
game_locks = {}


waiting_game = None
connections = {}

waiting_lock = threading.Lock()
clients = []
clients_lock = threading.Lock()
next_game_id = 1

def send_to_game(game, packet):

    data = pickle.dumps(packet)

    with clients_lock:

        for player in game.players:
            connections[player.id].sendall(data)

def handle_client(conn, addr,player_id):
    global waiting_game,next_game_id
    
    print(f"[NEW CONNECTION] {addr} connected.")
    with clients_lock:
        clients.append(conn)       
        p=player.Player(player_id)
        p.game = None
        connections[p.id] = conn
        

    connected = True
    while connected:
        if p.game is not None and p.game.started:
            if p.game.players[0].id == p.id:
                with game_locks[p.game.id]:
                    p.game.logic()
                    if p.game.game_over:
                        p.game.started = False
        try:
            message = conn.recv(1024*8)
            if not message:
                break

            message = pickle.loads(message)
            print(f"[{addr}] {message}")

            
            
                
            if message["msg_type"] == MSG_GAME_STATE:
                if p.game is None:
                    continue

                if p.game.game_over :
                    if not p.game.result_sent:
                        send_to_game(
                            p.game,
                            {
                                "msg_type": MSG_GAME_OVER,
                                "winner": p.game.winner.name,
                                "results": [(pl.name, pl.score) for pl in p.game.results]
                            }
                        )
                        p.game.result_sent = True

                else:

                    conn.sendall(
                        pickle.dumps(
                            {
                                "msg_type": MSG_GAME_STATE,
                                "game": p.game
                            })
                    )
                                
            

            
            if message['msg_type'] == MSG_CLICK:
                if p.game is None:
                    continue
                with clients_lock:
                    if not message['clicked_empty']:
                        for shape in p.game.shapes[:]:
                            if shape.id==message['shape_id']:
                                p.game.shapes.remove(shape)
                                shape.kill()

                                if shape.name==SHAPE_SHIELD :
                                    p.apply_shield()

                                if shape.name==SHAPE_ICE:
                                    
                                    for play in p.game.players:
                                        if play.id !=player_id:
                                            play.apply_freeze()
                    
                    p.handle_clicked(message['score'],message['clicked_empty'])

            elif message["msg_type"] == MSG_CREATE_GAME:

                with waiting_lock:

                    game = games.Game(next_game_id)
                    game_locks[game.id] = threading.Lock()
                    next_game_id += 1
                    game.host=p
                    game_list[game.id] = game

                    game.players.append(p)

                    p.game = game

                    waiting_game = game

                conn.sendall(
                    pickle.dumps(
                        {
                            "msg_type": MSG_WAITING
                        }
                    )
                )

            elif message["msg_type"] == MSG_JOIN_GAME:

                with waiting_lock:

                    if waiting_game is None:

                        conn.sendall(
                            pickle.dumps(
                                {
                                    "msg_type":MSG_ERROR
                                }
                            )
                        )
                    

                    else:

                        
                        game = waiting_game

                        waiting_game = None

                        game.started = True

                        game.set_time()

                        game.players.append(p)

                        p.game = game

                        

                        for pl in game.players:

                            connections[pl.id].sendall(
                                pickle.dumps(
                                {
                                    "msg_type": MSG_START_GAME,
                                    "game": game,
                                    "player_id": pl.id
                                })
                            )

                        

            if message['msg_type'] ==MSG_SET_DEFAULT:
                with clients_lock:
                    if p.game is not None:
                        

                        p.game.result_sent = False
                        
                        p.game.players.remove(p)

                        if p.game.id in game_list.keys():
                            del game_list[p.game.id]

                        p.reset()
        

        except ConnectionResetError:
            break

    with clients_lock:
        if conn in clients:
            clients.remove(conn)
        if p.game is not None:

            if p in p.game.players:
                p.game.players.remove(p)

            if len(p.game.players) == 0:

                if p.game.id in game_list:
                    del game_list[p.game.id]

            try :
                del game
            except TypeError as e:
                print(f"error : {e}")

            if p.game is not None:

                if p.game.host == p:

                    if len(p.game.players) > 1:
                        p.game.host = p.game.players[1]

    conn.close()
    print(f"[DISCONNECTED] {addr} disconnected.")



def start():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()
    print(f"[LISTENING] Server is listening on {HOST}:{PORT}")
    
    player_id=0

    while True:
        conn, addr = server.accept()
        
        player_id+=1
        thread = threading.Thread(target=handle_client, args=(conn, addr,player_id))
        thread.daemon = True  # Thread dies when main program exits
        thread.start()
        print(f"[ACTIVE CONNECTIONS] {threading.active_count() - 1}")
        

print("[STARTING] Server is starting...")
start()