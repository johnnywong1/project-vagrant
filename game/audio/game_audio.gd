## Music and sound effects. It only listens: the player's `noise` signal and the state of the player
## and enemies, so the move code knows nothing about sound. M mutes. Files and licenses: audio/CREDITS.md.
class_name GameAudio
extends Node

const KEY := KEY_M
const MUSIC := {"cellar_loop": -18.0, "cavern_ambient": -22.0}  # file: volume in dB
const VOLUME := {  # dB, evening out how loud the files were recorded
	"step": -12.0, "jump": -9.0, "grab": 4.0, "dash": 0.0, "land": -7.0, "swing": -8.0, "hit": -3.0,
	"block": -9.0, "perfect_block": -7.0, "parry": -5.0, "break": 0.0, "slam": -1.0, "player_hurt": -3.0,
	"player_die": -4.0, "goblin_alert": 0.0, "goblin_curious": -7.0, "goblin_hurt": -6.0, "enemy_die": -6.0,
	"wolf_alert": -3.0, "wolf_curious": -2.0, "wolf_hurt": -7.0, "snore": 8.0,
}
const VARIANTS := {"step": 4, "swing": 2, "hit": 2}

static var muted: bool = false
static var _music: Array[AudioStreamPlayer] = []  # under the root, so it plays on through restarts

var player: Player
var _silent: bool = DisplayServer.get_name() == "headless"  # tests: nothing to hear it with
var played: Array[String] = []  # the latest sounds, for the tests
var _hp: int = 0
var _seen: Dictionary = {}  # enemy id: what it was doing last frame


func _ready() -> void:
	_hp = player.hp
	player.noise.connect(_on_noise)
	_start_music.call_deferred()


func _unhandled_key_input(event: InputEvent) -> void:
	var key: InputEventKey = event as InputEventKey
	if key != null and key.pressed and not key.echo and key.physical_keycode == KEY:
		toggle()


static func toggle() -> void:
	muted = not muted
	AudioServer.set_bus_mute(0, muted)


func _start_music() -> void:
	if _silent or not _music.is_empty():
		return
	for file: String in MUSIC:
		var stream: AudioStreamOggVorbis = load("res://audio/music/%s.ogg" % file)
		stream.loop = true
		var music := AudioStreamPlayer.new()
		music.stream = stream
		music.volume_db = MUSIC[file]
		get_tree().root.add_child(music)
		music.play()
		_music.append(music)


## Plays a sound once: flat for the player's own, from a place in the world for everyone else's.
func play(sound: String, at: Vector2 = Vector2.INF) -> void:
	var count: int = VARIANTS.get(sound, 0)
	var file: String = sound if count == 0 else "%s_%d" % [sound, randi_range(1, count)]
	var stream: AudioStream = load("res://audio/sfx/%s.ogg" % file)
	played.append(sound)
	if played.size() > 16:
		played.pop_front()
	if _silent:
		return
	var voice: Node
	if at == Vector2.INF:
		var flat := AudioStreamPlayer.new()
		flat.stream = stream
		flat.volume_db = VOLUME[sound]
		flat.pitch_scale = randf_range(0.94, 1.06)
		voice = flat
	else:
		var placed := AudioStreamPlayer2D.new()
		placed.stream = stream
		placed.volume_db = VOLUME[sound]
		placed.pitch_scale = randf_range(0.94, 1.06)
		placed.max_distance = 320.0
		placed.position = at
		voice = placed
	add_child(voice)
	voice.connect(&"finished", voice.queue_free)
	voice.call(&"play")


## Each action has its own noise distance, which is how they are told apart here.
func _on_noise(_at: Vector2, radius: float) -> void:
	match radius:
		Player.CLIMB_NOISE:
			play("grab")
		Player.JUMP_NOISE:
			play("jump")
		Player.SWING_NOISE:
			play("swing")
		Player.RUN_NOISE:
			play("step")
		Player.LAND_NOISE:
			play("land")
		Player.HIT_NOISE:
			play("hit")
		Player.BLOCK_NOISE:
			play("block")
		Player.PARRY_NOISE:
			play("parry")
		Player.BREAK_NOISE:
			play("break")
		Player.SLAM_NOISE:
			play("slam")
		_:  # a dash and a perfect block carry equally far
			play("dash" if player.state == Player.State.DASH else "perfect_block")


func _physics_process(delta: float) -> void:
	if player.hp < _hp:
		play("player_die" if player.dead else "player_hurt")
	_hp = player.hp
	for node: Node in get_tree().get_nodes_in_group(&"enemies"):
		_listen(node as Enemy, delta)


func _listen(enemy: Enemy, delta: float) -> void:
	var id: int = enemy.get_instance_id()
	var kind: String = "wolf" if enemy is Wolf else "goblin"
	var was: Dictionary = _seen.get(id, {"hp": enemy.hp, "awareness": enemy.awareness, "snore": 0.5})
	var at: Vector2 = enemy.global_position
	if enemy.hp < was["hp"]:
		play("enemy_die" if enemy.dead else kind + "_hurt", at)
	elif not enemy.dead and enemy.awareness != was["awareness"] and enemy.awareness > was["awareness"]:
		play(kind + ("_alert" if enemy.awareness == Enemy.Awareness.ALERT else "_curious"), at)
	var snore: float = was["snore"]
	if enemy.asleep and not enemy.dead:
		snore -= delta
		if snore <= 0.0:
			snore = SnoreBubble.BREATH
			play("snore", at)
	_seen[id] = {"hp": enemy.hp, "awareness": enemy.awareness, "snore": snore}
