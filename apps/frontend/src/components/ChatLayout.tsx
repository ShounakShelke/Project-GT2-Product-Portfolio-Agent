import React from "react";
import { TokenTrackerCard } from "./cards/TokenTrackerCard";

export function ChatLayout() {
  return (
    <div className="flex h-screen bg-gray-50 text-gray-900">
      {/* Sidebar */}
      <div className="w-64 bg-white p-4 hidden md:flex flex-col border-r border-gray-200 shadow-sm">
        <div className="flex items-center mb-6">
          <div className="text-3xl font-serif font-bold text-[#0033a0] tracking-wider">
            TML
          </div>
          <div className="ml-2 text-sm text-gray-500 font-medium">Profolio</div>
        </div>
        <button className="bg-[#0033a0] text-white p-2 rounded shadow hover:bg-blue-800 transition-colors mb-4">
          New Chat
        </button>
        <div className="flex-1 overflow-y-auto text-gray-600 text-sm">Recent Chats...</div>
      </div>
      
      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col relative bg-gray-50">
        <div className="p-4 border-b border-gray-200 flex justify-between items-center bg-white shadow-sm">
          <select className="bg-gray-50 border border-gray-300 p-2 rounded text-sm text-gray-700 outline-none focus:ring-1 focus:ring-[#0033a0]">
            <option>MaxThinking (Deep Research)</option>
            <option>Portfolio-Flash</option>
            <option>Portfolio-Flash(Max)</option>
            <option>Portfolio</option>
            <option>Portfolio(Max)</option>
          </select>
          <TokenTrackerCard />
        </div>
        <div className="bg-white p-2 text-xs flex justify-center space-x-4 border-b border-gray-200 shadow-sm">
          <span className="text-gray-500 font-medium mr-2">Pipeline Status:</span>
          <span className="text-green-400">✓ Intent</span>
          <span className="text-green-400">✓ Retrieval</span>
          <span className="text-yellow-400">↻ Graph Search</span>
          <span className="text-gray-500">○ Context Builder</span>
          <span className="text-gray-500">○ Formatting</span>
        </div>
        <div className="flex-1 overflow-y-auto p-4 pb-32">
          {/* Chat messages stream here */}
          <div className="text-center text-gray-300 mt-20 text-3xl font-bold flex flex-col items-center">
            <span className="text-5xl font-serif text-[#0033a0] opacity-20 mb-2">TML</span>
            Profolio Intelligence
          </div>
        </div>
        <div className="absolute bottom-0 w-full p-4 bg-transparent bg-gradient-to-t from-gray-50 to-transparent">
          <div className="max-w-3xl mx-auto flex items-center bg-white border border-gray-300 shadow-md rounded-lg p-2">
            <input
              type="text"
              className="flex-1 bg-transparent p-2 text-gray-900 outline-none placeholder-gray-400"
              placeholder="Message Profolio..."
            />
            <button className="p-2 px-4 bg-[#0033a0] text-white rounded hover:bg-blue-800 transition-colors font-medium">
              Send
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
