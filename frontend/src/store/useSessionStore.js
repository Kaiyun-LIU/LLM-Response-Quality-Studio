import { create } from "zustand";

function getUserId() {
  let uid = localStorage.getItem("uid");
  if (!uid) {
    uid = crypto.randomUUID();
    localStorage.setItem("uid", uid);
  }
  return uid;
}

const useSessionStore = create((set) => ({
  uid: getUserId(),
  sid: 0,
  setSid: (sid) => set({ sid }),
  session: { messages: [], errors: [] },
  setSessionMessages: (messages) =>
    set((state) => ({ session: { ...state.session, messages } })),
}));

export default useSessionStore;
