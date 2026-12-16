extends Node3D
const IDS = ["A1","A2","B1","B2","C1","C2"]
var model: Node3D
var camera: Camera3D
var screws = {}
var covers = {}
var removed = {}
var busy = false
var finished = false
var yaw = 0.0
var dragging = false
var moved = false
var down_pos = Vector2.ZERO
var hud: Control
var count_label: Label
var task_label: Label
var message_label: Label
var progress: ProgressBar
var win: Panel
var sound: AudioStreamPlayer
var sound_on = true
var smoke = false
var gold_material: StandardMaterial3D
func _ready():
    smoke = "--smoke" in OS.get_cmdline_user_args()
    setup_world()
    build_hud()
    sound = AudioStreamPlayer.new()
    add_child(sound)
    start_game()
    if smoke:
        call_deferred("run_smoke")
func material(c: Color, metallic: float = 0.0, rough: float = 0.5) -> StandardMaterial3D:
    var m = StandardMaterial3D.new()
    m.albedo_color = c
    m.metallic = metallic
    m.roughness = rough
    return m
func cylinder(r: float, h: float, pos: Vector3, mat: StandardMaterial3D):
    var mesh = CylinderMesh.new()
    mesh.top_radius = r
    mesh.bottom_radius = r
    mesh.height = h
    mesh.radial_segments = 64
    var o = MeshInstance3D.new()
    o.mesh = mesh
    o.material_override = mat
    add_child(o)
    o.position = pos
    return o
func setup_world():
    var world = WorldEnvironment.new()
    var e = Environment.new()
    e.background_mode = Environment.BG_COLOR
    e.background_color = Color("#123144")
    e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    e.ambient_light_color = Color("#b8d8e9")
    e.ambient_light_energy = 0.70
    world.environment = e
    add_child(world)
    camera = Camera3D.new()
    add_child(camera)
    camera.position = Vector3(0, 2.9, 8.9)
    camera.fov = 37
    camera.look_at(Vector3(0, 1.77, 0))
    camera.current = true
    add_light(Vector3(-38,-35,0),Color("#ffe0b4"),1.55,true)
    add_light(Vector3(-25,135,0),Color("#8dccff"),0.85,false)
    add_light(Vector3(-42,170,0),Color("#ffb870"),0.65,false)
    var stage_mat = material(Color("#20485c"),0.18,0.42)
    gold_material = material(Color("#ffc36b"),0.36,0.25)
    cylinder(2.0,0.16,Vector3(0,-0.08,0),stage_mat)
    cylinder(2.05,0.04,Vector3(0,-0.19,0),gold_material)
    cylinder(2.1,0.14,Vector3(0,-0.28,0),material(Color("#102938"),0.10,0.55))
    var floor = MeshInstance3D.new()
    var plane = PlaneMesh.new()
    plane.size = Vector2(80,80)
    floor.mesh = plane
    floor.material_override = material(Color("#143348"),0,0.73)
    add_child(floor)
    floor.position.y = -0.37
func add_light(rot: Vector3, c: Color, energy: float, shadows: bool):
    var light = DirectionalLight3D.new()
    light.rotation_degrees = rot
    light.light_color = c
    light.light_energy = energy
    light.shadow_enabled = shadows
    light.directional_shadow_max_distance = 15.0
    add_child(light)
func panel_style(c: Color, radius: int, border: Color = Color.TRANSPARENT) -> StyleBoxFlat:
    var style = StyleBoxFlat.new()
    style.bg_color = c
    style.set_corner_radius_all(radius)
    style.set_border_width_all(1 if border.a > 0 else 0)
    style.border_color = border
    return style
func make_label(parent: Node, txt: String, pos: Vector2, sz: Vector2, font: int, c: Color, center: bool = false) -> Label:
    var l = Label.new()
    l.text = txt
    l.position = pos
    l.size = sz
    l.add_theme_font_size_override("font_size",font)
    l.add_theme_color_override("font_color",c)
    l.mouse_filter = Control.MOUSE_FILTER_IGNORE
    if center:
        l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
    parent.add_child(l)
    return l
func make_button(parent: Node, txt: String, pos: Vector2, sz: Vector2, action: Callable, primary: bool = false) -> Button:
    var b = Button.new()
    b.text = txt
    b.position = pos
    b.size = sz
    b.add_theme_font_size_override("font_size",16)
    b.add_theme_color_override("font_color",Color("#172c35") if primary else Color("#e6f2f3"))
    b.add_theme_stylebox_override("normal",panel_style(Color("#ffca78") if primary else Color("#254c60"),14))
    b.add_theme_stylebox_override("hover",panel_style(Color("#ffe0a3") if primary else Color("#356479"),14))
    b.add_theme_stylebox_override("pressed",panel_style(Color("#e4a85e") if primary else Color("#183e54"),14))
    b.focus_mode = Control.FOCUS_NONE
    b.pressed.connect(action)
    parent.add_child(b)
    return b
func build_hud():
    var canvas = CanvasLayer.new()
    add_child(canvas)
    hud = Control.new()
    hud.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    hud.mouse_filter = Control.MOUSE_FILTER_IGNORE
    canvas.add_child(hud)
    make_label(hud,"T O Y F I X   /   W O R K S H O P",Vector2(26,21),Vector2(480,25),13,Color("#8bcbd6"))
    make_label(hud,"PROJECT T-01",Vector2(25,47),Vector2(405,43),31,Color("#fff0d5"))
    make_label(hud,"01 / FIRST CONTACT",Vector2(27,94),Vector2(470,24),13,Color("#91afbc"))
    count_label = make_label(hud,"00 / 06",Vector2(26,128),Vector2(180,33),24,Color("#ffca78"))
    progress = ProgressBar.new()
    progress.position = Vector2(161,144)
    progress.size = Vector2(351,9)
    progress.max_value = 6
    progress.show_percentage = false
    progress.add_theme_stylebox_override("background",panel_style(Color("#315264"),7))
    progress.add_theme_stylebox_override("fill",panel_style(Color("#ffc56e"),7))
    progress.mouse_filter = Control.MOUSE_FILTER_IGNORE
    hud.add_child(progress)
    task_label = make_label(hud,"REMOVE THE SHELL",Vector2(26,174),Vector2(488,28),15,Color("#d8ecee"),true)
    message_label = make_label(hud,"Tap a brass screw to loosen it.",Vector2(22,646),Vector2(496,32),17,Color("#e0f0f2"),true)
    make_label(hud,"DRAG TO ROTATE  /  TAP TO REMOVE",Vector2(22,681),Vector2(496,23),12,Color("#93b5c3"),true)
    make_button(hud,"RESET",Vector2(25,723),Vector2(150,49),reset_pressed)
    make_button(hud,"HINT",Vector2(185,723),Vector2(170,49),hint_pressed,true)
    make_button(hud,"SOUND",Vector2(365,723),Vector2(150,49),toggle_sound)
    win = Panel.new()
    win.position = Vector2(36,264)
    win.size = Vector2(468,254)
    win.add_theme_stylebox_override("panel",panel_style(Color("#103344"),25,Color("#dcaa65")))
    hud.add_child(win)
    make_label(win,"CORE UNLOCKED",Vector2(0,25),Vector2(468,40),29,Color("#ffda91"),true)
    make_label(win,"6 / 6   •   ALL SCREWS REMOVED",Vector2(0,77),Vector2(468,30),15,Color("#abdae2"),true)
    make_label(win,"T-01  /  JOB COMPLETE",Vector2(0,119),Vector2(468,30),19,Color("#fff0d5"),true)
    make_button(win,"PLAY AGAIN",Vector2(103,170),Vector2(262,54),reset_pressed,true)
    win.hide()
func start_game():
    if is_instance_valid(model):
        remove_child(model)
        model.queue_free()
    var scene = load("res://toby.glb") as PackedScene
    assert(scene != null)
    model = scene.instantiate() as Node3D
    add_child(model)
    screws.clear()
    covers.clear()
    removed.clear()
    for id in IDS:
        var n = model.find_child("Screw_"+id,true,false) as Node3D
        assert(n != null,"Missing screw "+id)
        screws[id] = n
    for id in ["A","B"]:
        var n = model.find_child("Cover_"+id,true,false) as Node3D
        assert(n != null,"Missing cover "+id)
        covers[id] = n
    yaw = 0
    busy = false
    finished = false
    win.hide()
    refresh("Tap a brass screw to loosen it.")
    print("TOYFIX_READY")
    call_deferred("print_target")
func reset_pressed():
    if not busy:
        start_game()
func toggle_sound():
    sound_on = not sound_on
    refresh("Sound on." if sound_on else "Sound off.")
func outer_done() -> bool:
    return removed.has("A1") and removed.has("A2") and removed.has("B1") and removed.has("B2")
func available(id: String) -> bool:
    return not removed.has(id) and (not id.begins_with("C") or outer_done())
func next_id() -> String:
    for id in IDS:
        if available(id):
            return id
    return ""
func print_target():
    if smoke or finished:
        return
    var id = next_id()
    if id != "":
        var p = camera.unproject_position(screws[id].global_position + Vector3(0,0,0.05))
        print("TOYFIX_TARGET "+str(p.x)+" "+str(p.y)+" "+id)
func refresh(msg: String):
    count_label.text = "%02d / 06" % removed.size()
    progress.value = removed.size()
    task_label.text = "JOB COMPLETE" if finished else ("RELEASE THE CORE" if outer_done() else "REMOVE THE SHELL")
    message_label.text = msg
func hint_pressed():
    if busy or finished:
        return
    var id = next_id()
    if id == "":
        return
    var n: Node3D = screws[id]
    var t = create_tween()
    t.tween_property(n,"scale",Vector3.ONE*1.35,0.16)
    t.tween_property(n,"scale",Vector3.ONE,0.18)
    refresh("Look for the pulsing brass screw.")
func _unhandled_input(event):
    if busy or finished:
        return
    if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
        if event.pressed:
            dragging = true
            moved = false
            down_pos = event.position
        elif dragging:
            dragging = false
            if not moved:
                pick_screw(event.position)
    elif event is InputEventMouseMotion and dragging:
        if event.position.distance_to(down_pos) > 8:
            moved = true
        if moved:
            yaw = clamp(yaw + event.relative.x*0.008,-0.85,0.85)
            model.rotation.y = yaw
func pick_screw(pos: Vector2):
    var nearest = ""
    var dist = 34.0
    for id in IDS:
        if available(id):
            var n: Node3D = screws[id]
            var p = camera.unproject_position(n.global_position)
            var d = p.distance_to(pos)
            if d < dist:
                dist = d
                nearest = id
    if nearest != "":
        remove_screw(nearest)
func tone(success: bool = false):
    if not sound_on or smoke:
        return
    var wav = AudioStreamWAV.new()
    wav.format = AudioStreamWAV.FORMAT_16_BITS
    wav.mix_rate = 22050
    wav.stereo = false
    var samples = 6000 if success else 2200
    var bytes = PackedByteArray()
    bytes.resize(samples*2)
    for i in range(samples):
        var t = float(i)/22050.0
        var f = 720.0 if success else 260.0
        var val = (sin(TAU*f*t)+0.35*sin(TAU*f*2.4*t))*exp(-t*19.0)
        bytes.encode_s16(i*2,int(clamp(val*7000,-30000,30000)))
    wav.data = bytes
    sound.stream = wav
    sound.play()
func sparks(at: Vector3):
    if smoke:
        return
    for i in range(8):
        var o = MeshInstance3D.new()
        var mesh = SphereMesh.new()
        mesh.radius = 0.027
        mesh.height = 0.054
        o.mesh = mesh
        o.material_override = gold_material
        add_child(o)
        o.global_position = at
        var a = float(i)*TAU/8.0
        var t = create_tween().set_parallel()
        t.tween_property(o,"global_position",at+Vector3(cos(a)*0.42,sin(a)*0.42,0.28),0.35)
        t.tween_property(o,"scale",Vector3.ZERO,0.35)
        t.finished.connect(o.queue_free)
func remove_screw(id: String):
    if busy or finished or not available(id):
        return
    busy = true
    var n: Node3D = screws[id]
    var start = n.position
    sparks(n.global_position)
    tone()
    var t = create_tween().set_parallel()
    t.tween_property(n,"rotation:z",n.rotation.z+TAU*2.0,0.36).set_trans(Tween.TRANS_CUBIC)
    t.tween_property(n,"position",start+Vector3(0,0,0.48),0.36)
    await t.finished
    var fly = create_tween().set_parallel()
    fly.tween_property(n,"position",start+Vector3(0,1.5,1.2),0.23)
    fly.tween_property(n,"scale",Vector3.ZERO,0.23)
    await fly.finished
    n.hide()
    removed[id] = true
    var g = id.substr(0,1)
    if g != "C" and removed.has(g+"1") and removed.has(g+"2"):
        var cover: Node3D = covers[g]
        var dir = -1.0 if g == "A" else 1.0
        var slide = create_tween().set_parallel()
        slide.tween_property(cover,"position",cover.position+Vector3(dir*0.8,-0.65,0.9),0.5).set_trans(Tween.TRANS_CUBIC)
        slide.tween_property(cover,"rotation:z",dir*0.8,0.5)
        slide.tween_property(cover,"scale",Vector3.ONE*0.03,0.5)
        await slide.finished
        cover.hide()
        tone(true)
    if removed.size() == 6:
        finished = true
        refresh("Perfect work. Core unlocked.")
        tone(true)
        win.show()
        print("TOYFIX_CLEARED")
    else:
        refresh("Core screws exposed!" if outer_done() else "Nice! Keep loosening the shell.")
    busy = false
    print_target()
func run_smoke():
    assert(screws.size() == 6 and covers.size() == 2)
    assert(not available("C1"))
    for id in IDS:
        assert(available(id))
        await remove_screw(id)
        assert(removed.has(id))
    assert(finished and removed.size() == 6)
    assert(not covers["A"].visible and not covers["B"].visible)
    start_game()
    assert(removed.is_empty() and not finished)
    print("TOYFIX_SMOKE_OK")
    get_tree().quit(0)
