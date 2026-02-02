"use client";

import React from "react";
import Link from "next/link";
import Image from "next/image";
import SidebarItem from "@/components/Sidebar/SidebarItem";
import ClickOutside from "@/components/ClickOutside";
import useLocalStorage from "@/hooks/useLocalStorage";

interface SidebarProps {
  sidebarOpen: boolean;
  setSidebarOpen: (arg: boolean) => void;
  sidebarExpanded?: boolean;
  setSidebarExpanded?: (arg: boolean) => void;
}

const menuGroups = [
  {
    name: "Camp Impact",
    menuItems: [
      { icon: null, label: "Geo-Queue", route: "/cities" },
      { icon: null, label: "Leads", route: "/leads" },
    ],
  },
];

const Sidebar = ({ sidebarOpen, setSidebarOpen, sidebarExpanded = true, setSidebarExpanded }: SidebarProps) => {
  const [pageName, setPageName] = useLocalStorage("selectedMenu", "leads");

  return (
    <ClickOutside onClick={() => setSidebarOpen(false)}>
      <aside
        className={`fixed left-0 top-0 z-9999 flex h-screen w-72.5 flex-col overflow-y-hidden bg-black duration-300 ease-linear dark:bg-boxdark ${sidebarOpen ? "translate-x-0" : "-translate-x-full"
          } ${sidebarExpanded ? "lg:translate-x-0" : "lg:-translate-x-full"}`}
      >
        {/* <!-- SIDEBAR HEADER --> */}
        <div className="flex items-center justify-between gap-2 px-6 py-5.5 lg:py-6.5">
          <Link href="/leads" className="flex items-center gap-2.5">
            <Image
              width={36}
              height={36}
              src="/images/logo/campact-logo.svg"
              alt=""
              className="h-9 w-9 flex-shrink-0"
            />
            <span className="text-lg font-semibold tracking-tight text-white">
              Campact
            </span>
          </Link>

          <button
            onClick={() => setSidebarOpen(!sidebarOpen)}
            aria-controls="sidebar"
            className="block lg:hidden"
          >
            <svg
              className="fill-current"
              width="20"
              height="18"
              viewBox="0 0 20 18"
              fill="none"
              xmlns="http://www.w3.org/2000/svg"
            >
              <path
                d="M19 8.175H2.98748L9.36248 1.6875C9.69998 1.35 9.69998 0.825 9.36248 0.4875C9.02498 0.15 8.49998 0.15 8.16248 0.4875L0.399976 8.3625C0.0624756 8.7 0.0624756 9.225 0.399976 9.5625L8.16248 17.4375C8.31248 17.5875 8.53748 17.7 8.76248 17.7C8.98748 17.7 9.17498 17.625 9.36248 17.475C9.69998 17.1375 9.69998 16.6125 9.36248 16.275L3.02498 9.8625H19C19.45 9.8625 19.825 9.4875 19.825 9.0375C19.825 8.55 19.45 8.175 19 8.175Z"
                fill=""
              />
            </svg>
          </button>
        </div>
        {/* <!-- SIDEBAR HEADER --> */}

        <div className="no-scrollbar flex flex-col overflow-y-auto duration-300 ease-linear flex-1">
          {/* <!-- Sidebar Menu --> */}
          <nav className="mt-5 px-4 py-4 lg:mt-9 lg:px-6">
            {menuGroups.map((group, groupIndex) => (
              <div key={groupIndex}>
                {/* {group.name !== "" && ( */}
                <h3 className="mb-4 ml-4 text-sm font-semibold text-bodydark2">
                  {group.name}
                </h3>
                {/* )} */}

                <ul className="mb-6 flex flex-col gap-1.5">
                  {group.menuItems.map((menuItem, menuIndex) => (
                    <SidebarItem
                      key={menuIndex}
                      item={menuItem}
                      pageName={pageName}
                      setPageName={setPageName}
                    />
                  ))}
                </ul>
              </div>
            ))}
          </nav>
          {/* <!-- Sidebar Menu --> */}
        </div>

        {/* Toggle Button for Desktop */}
        <div className="hidden lg:flex justify-end p-4">
          <button
            onClick={() => setSidebarExpanded && setSidebarExpanded(!sidebarExpanded)}
            className="text-bodydark2 hover:text-white"
          >
            {/* Left arrow icon */}
            <svg className="fill-current w-6 h-6 rotate-180" viewBox="0 0 20 20" xmlns="http://www.w3.org/2000/svg">
              <path d="M10 18a8 8 0 100-16 8 8 0 000 16zm.707-10.707l-2.828 2.828a1 1 0 000 1.414l2.828 2.828a1 1 0 101.414-1.414L10.414 11H15a1 1 0 100-2h-4.586l1.293-1.293a1 1 0 00-1.414-1.414z" />
            </svg>
          </button>
        </div>
      </aside>

      {/* Toggle Button when collapsed (floating or fixed on left edge) */}
      {!sidebarExpanded && (
        <button
          onClick={() => setSidebarExpanded && setSidebarExpanded(true)}
          className="fixed top-4 left-4 z-50 p-2 bg-white rounded-md shadow-md dark:bg-boxdark hidden lg:block"
        >
          {/* Right hamburger or arrow */}
          <svg className="fill-current w-6 h-6 text-black dark:text-white" viewBox="0 0 20 20" xmlns="http://www.w3.org/2000/svg">
            <path d="M4 6h12v2H4V6zm0 5h12v2H4v-2zm0 5h12v2H4v-2z" />
          </svg>
        </button>
      )}

    </ClickOutside>
  );
};

export default Sidebar;
