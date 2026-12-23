import ctypes, os, sys
pob = sys.argv[1]
script = sys.argv[2]
args = sys.argv[3:]
os.chdir(pob)
os.add_dll_directory(pob)
lua = ctypes.CDLL(os.path.join(pob, "lua51.dll"))
lua.luaL_newstate.restype = ctypes.c_void_p
L = lua.luaL_newstate()
lua.luaL_openlibs.argtypes = [ctypes.c_void_p]
lua.luaL_openlibs(L)
lua.luaL_loadfile.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
lua.lua_pcall.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_int]
lua.lua_tolstring.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p]
lua.lua_tolstring.restype = ctypes.c_char_p
lua.lua_pushstring.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
lua.lua_setfield.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_char_p]
lua.lua_createtable.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
lua.lua_rawseti.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
LUA_GLOBALSINDEX = -10002
lua.lua_createtable(L, len(args), 0)
for i, a in enumerate(args, 1):
    lua.lua_pushstring(L, a.encode("utf-8"))
    lua.lua_rawseti(L, -2, i)
lua.lua_setfield(L, LUA_GLOBALSINDEX, b"arg")
if lua.luaL_loadfile(L, script.encode("utf-8")) != 0 or lua.lua_pcall(L, 0, 0, 0) != 0:
    print("LUA ERROR:", lua.lua_tolstring(L, -1, None).decode("utf-8", "replace"))
    sys.exit(1)
