/* CangNext system sound adapter. No Lua ABI calls, hooks, IPC, or typed data. */
__declspec(dllimport) int __stdcall MessageBeep(unsigned int type);

/* Lua's C function ABI is int (*)(lua_State *). This entry point does not
 * access the stack and returns zero Lua results. */
__declspec(dllexport) int __cdecl CangNextBeep(void *lua_state) {
    (void)lua_state;
    MessageBeep(0xffffffffu);
    return 0;
}
