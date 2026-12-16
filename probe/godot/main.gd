extends Node3D
var model: Node3D
func _ready():
    var env = WorldEnvironment.new()
    env.environment = Environment.new()
    env.environment.background_mode = Environment.BG_COLOR
    env.environment.background_color = Color("#293d48")
    env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    env.environment.ambient_light_color = Color("#d6e7ff")
    env.environment.ambient_light_energy = 0.6
    add_child(env)
    var cam = Camera3D.new()
    add_child(cam)
    cam.position = Vector3(4,3,6)
    cam.look_at(Vector3(0,1.5,0))
    cam.current = true
    var sun = DirectionalLight3D.new()
    sun.rotation_degrees = Vector3(-45,-30,0)
    sun.light_energy = 1.6
    add_child(sun)
    var res = load("res://robot.glb")
    assert(res is PackedScene, "GLB import failed")
    model = res.instantiate()
    add_child(model)
    print("GODOT_MODEL_OK")
func _process(delta):
    if is_instance_valid(model):
        model.rotate_y(delta * 0.45)
