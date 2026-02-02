"use client";
import React, { useState } from "react";
import Sidebar from "@/components/Sidebar";

export default function DefaultLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  // New state for desktop sidebar toggle. Default to true (open).
  const [sidebarExpanded, setSidebarExpanded] = useState(true);

  return (
    <div className="flex">
      <Sidebar
        sidebarOpen={sidebarOpen}
        setSidebarOpen={setSidebarOpen}
        sidebarExpanded={sidebarExpanded}
        setSidebarExpanded={setSidebarExpanded}
      />

      <div className={`relative flex flex-1 flex-col transition-all duration-300 ease-linear ${sidebarExpanded ? "lg:ml-72.5" : "lg:ml-0"}`}>
        {/* Mobile-only: hamburger to open sidebar */}
        <div className="sticky top-0 z-998 flex items-center border-b border-stroke bg-white px-4 py-3 dark:border-strokedark dark:bg-boxdark lg:hidden">
          <button
            type="button"
            aria-controls="sidebar"
            onClick={() => setSidebarOpen(true)}
            className="rounded-sm border border-stroke bg-white p-2 shadow-sm dark:border-strokedark dark:bg-boxdark"
          >
            <span className="block h-5 w-5">
              <span className="block h-0.5 w-full rounded-sm bg-black dark:bg-white" />
              <span className="mt-1 block h-0.5 w-full rounded-sm bg-black dark:bg-white" />
              <span className="mt-1 block h-0.5 w-full rounded-sm bg-black dark:bg-white" />
            </span>
          </button>
        </div>

        <main>
          <div className="mx-auto max-w-screen-2xl p-4 md:p-6 2xl:p-10">
            {children}
          </div>
        </main>
      </div>
    </div>
  );
}
