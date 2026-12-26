extends Node3D
func _ready():
	var o := XROrigin3D.new(); add_child(o)
	var c := XRCamera3D.new(); o.add_child(c)
	var xr := XRServer.find_interface("OpenXR")
	if xr and xr.is_initialized(): get_viewport().use_xr = true
	var m := MeshInstance3D.new(); m.mesh = BoxMesh.new(); m.position = Vector3(0, 1, -2); add_child(m)
	var l := DirectionalLight3D.new(); l.rotation = Vector3(-.8, .5, 0); add_child(l)
	print("PNU boot ok")
