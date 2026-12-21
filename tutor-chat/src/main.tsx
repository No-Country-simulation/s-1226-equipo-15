import { createRoot } from "react-dom/client";
import { ChatProvider } from "./chat/ChatContext";
import { ChatView } from "./chat/ChatView";
import { streamChat } from "./chat/api";
import { mockStream } from "./chat/mock";

// Sustituir por los cursos reales cuando exista el endpoint.
const courses = [{ id: "referencia", name: "Curso de referencia" }];
const stream = import.meta.env.VITE_MOCK === "1" ? mockStream : streamChat;

createRoot(document.getElementById("root")!).render(
  <ChatProvider stream={stream}><ChatView courses={courses} /></ChatProvider>,
);
