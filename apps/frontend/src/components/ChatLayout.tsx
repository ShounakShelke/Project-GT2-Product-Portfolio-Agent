import React from "react";
export function ChatLayout() {
  return (
    <div className="flex h-screen bg-gray-900 text-white">
      <div className="w-64 bg-gray-800 p-4 hidden md:flex flex-col">
        <button className="bg-blue-600 p-2 rounded mb-4">New Chat</button>
        <div className="flex-1 overflow-y-auto">Recent Chats...</div>
      </div>
      <div className="flex-1 flex flex-col relative">
        <div className="p-4 border-b border-gray-700 flex justify-center">
          <select className="bg-gray-800 p-2 rounded text-sm">
            <option>MaxThinking (Deep Research)</option>
            <option>Portfolio V2</option>
            <option>Portfolio V1</option>
          </select>
        </div>
        <div className="flex-1 overflow-y-auto p-4 pb-32">
          {/* Chat messages stream here */}
          <div className="text-center text-gray-500 mt-20 text-3xl font-bold">
            GT2 Intelligence
          </div>
        </div>
        <div className="absolute bottom-0 w-full p-4 bg-gray-900">
          <div className="max-w-3xl mx-auto flex items-center bg-gray-800 rounded-lg p-2">
            <input
              type="text"
              className="flex-1 bg-transparent p-2 outline-none"
              placeholder="Message GT2..."
            />
            <button className="p-2 bg-blue-600 rounded">Send</button>
          </div>
        </div>
      </div>
    </div>
  );
}
