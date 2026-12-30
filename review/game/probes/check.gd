extends SceneTree
func _initialize():
    var doc = GLTFDocument.new()
    var state = GLTFState.new()
    var code = doc.append_from_file(OS.get_cmdline_user_args()[0],state)
    if code!=OK:
        quit(1)
        return
    var root3 = doc.generate_scene(state)
    print(root3.get_tree_string_pretty())
    if root3.get_child_count() > 0: print(root3.get_child(0).get_class())
    var meshes = [root3] if root3 is MeshInstance3D else root3.find_children("*","MeshInstance3D",true,false)
    if meshes.size()==0: meshes=root3.find_children("*","ImporterMeshInstance3D",true,false)
    if meshes.size()!=1:
        print(root3.get_class(), " mesh count ", meshes.size())
        root3.free()
        quit(2)
        return
    var m = meshes[0].mesh
    if m is ImporterMesh: m=m.get_mesh()
    print("RESULT ", m.get_faces().size()/3," triangles ", m.get_aabb().size)
    var ok = m.get_faces().size()==1620 and m.get_aabb().size.is_equal_approx(Vector3(7.12,7.12,.46))
    root3.free()
    quit(0 if ok else 3)
