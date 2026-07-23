import { useRef, useEffect } from "react";
import { motion } from "framer-motion";
import { ArrowUp, Square } from "lucide-react";
import { cn } from "@/lib/utils";
import { ModelSelector, type ChatbotVersion } from "./ModelSelector";

export type ChatInputProps = {
  input: string;
  setInput: (value: string) => void;
  onSubmit: () => void;
  onKeyDown: (e: React.KeyboardEvent<HTMLTextAreaElement>) => void;
  chatbotVersion: ChatbotVersion;
  setChatbotVersion: (version: ChatbotVersion) => void;
  maxThinking: boolean;
  setMaxThinking: (enabled: boolean) => void;
  isStreaming: boolean;
  onStop?: () => void;
  className?: string;
};

export function ChatInput({
  input,
  setInput,
  onSubmit,
  onKeyDown,
  chatbotVersion,
  setChatbotVersion,
  maxThinking,
  setMaxThinking,
  isStreaming,
  onStop,
  className,
}: ChatInputProps) {
  const taRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    if (!isStreaming) {
      taRef.current?.focus();
    }
  }, [isStreaming]);

  useEffect(() => {
    const textarea = taRef.current;
    if (textarea) {
      textarea.style.height = "auto";
      textarea.style.height = Math.min(textarea.scrollHeight, 224) + "px";
    }
  }, [input]);

  function handleSubmit() {
    const trimmed = input.trim();
    if (!trimmed || isStreaming) return;
    onSubmit();
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className={cn("w-full max-w-3xl mx-auto flex flex-col gap-1 relative", className)}
    >
      <div className="flex items-center px-1">
        <ModelSelector
          chatbotVersion={chatbotVersion}
          setChatbotVersion={setChatbotVersion}
          maxThinking={maxThinking}
          setMaxThinking={setMaxThinking}
        />
      </div>

      <div className="rounded-[24px] border border-border/40 bg-muted/40 px-2 py-1 shadow-sm focus-within:ring-1 focus-within:ring-border transition-all duration-200 backdrop-blur-md">
        <div className="flex items-end gap-2">
          <textarea
            ref={taRef}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={onKeyDown}
            rows={1}
            placeholder="Ask TMD-AI..."
            className="min-h-[36px] max-h-48 flex-1 resize-none bg-transparent px-3 py-2 text-[14px] text-foreground placeholder:text-muted-foreground focus:outline-none leading-relaxed"
          />

          {isStreaming ? (
            <button
              type="button"
              onClick={onStop}
              aria-label="Stop generating"
              className="mb-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-muted-foreground/20 text-foreground transition hover:bg-muted-foreground/30"
            >
              <Square className="h-3.5 w-3.5 fill-current" />
            </button>
          ) : (
            <button
              type="button"
              onClick={handleSubmit}
              disabled={!input.trim()}
              aria-label="Send message"
              className="mb-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-tata-blue text-white transition hover:bg-tata-indigo disabled:bg-muted disabled:text-muted-foreground disabled:opacity-50"
            >
              <ArrowUp className="h-4 w-4" />
            </button>
          )}
        </div>
      </div>
    </motion.div>
  );
}
