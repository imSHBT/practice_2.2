import ctypes
import ctypes.wintypes
import os
import time
from datetime import datetime

class SystemMonitor:
    def __init__(self):
        self._last_idle = 0
        self._last_kernel = 0
        self._last_user = 0
        self._last_total = 0
        
    def get_cpu_usage(self):
        class FILETIME(ctypes.Structure):
            _fields_ = [("dwLowDateTime", ctypes.wintypes.DWORD),
                       ("dwHighDateTime", ctypes.wintypes.DWORD)]
        
        kernel32 = ctypes.windll.kernel32
        
        idle_time = FILETIME()
        kernel_time = FILETIME()
        user_time = FILETIME()
        
        kernel32.GetSystemTimes(
            ctypes.byref(idle_time),
            ctypes.byref(kernel_time),
            ctypes.byref(user_time)
        )
        
        def filetime_to_int(ft):
            return (ft.dwHighDateTime << 32) + ft.dwLowDateTime
        
        idle = filetime_to_int(idle_time)
        kernel = filetime_to_int(kernel_time)
        user = filetime_to_int(user_time)
        total = kernel + user
        
        if self._last_total > 0:
            idle_diff = idle - self._last_idle
            total_diff = total - self._last_total
            
            if total_diff > 0:
                cpu_usage = 100.0 - (idle_diff / total_diff) * 100.0
                cpu_usage = max(0.0, min(100.0, cpu_usage))
            else:
                cpu_usage = 0.0
        else:
            cpu_usage = 0.0
        
        self._last_idle = idle
        self._last_kernel = kernel
        self._last_user = user
        self._last_total = total
        
        return round(cpu_usage, 2)
    
    def get_memory_usage(self):

        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.wintypes.DWORD),
                ("dwMemoryLoad", ctypes.wintypes.DWORD),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]
        
        memory_status = MEMORYSTATUSEX()
        memory_status.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        
        kernel32 = ctypes.windll.kernel32
        kernel32.GlobalMemoryStatusEx(ctypes.byref(memory_status))
        
        total_mb = memory_status.ullTotalPhys / (1024 * 1024)
        available_mb = memory_status.ullAvailPhys / (1024 * 1024)
        used_mb = total_mb - available_mb
        percentage = (used_mb / total_mb) * 100
        
        return {
            'total_mb': round(total_mb, 2),
            'used_mb': round(used_mb, 2),
            'available_mb': round(available_mb, 2),
            'percentage': round(percentage, 2)
        }
    
    def get_disk_usage(self):

        drives = []
        drive_mask = ctypes.windll.kernel32.GetLogicalDrives()
        
        for i in range(26):
            if drive_mask & (1 << i):
                drive_letter = chr(65 + i) + ":\\"
                drives.append(drive_letter)
        
        disk_info = []
        
        for drive in drives:
            try:
                free_bytes = ctypes.c_ulonglong(0)
                total_bytes = ctypes.c_ulonglong(0)
                free_bytes_call = ctypes.c_ulonglong(0)
                
                result = ctypes.windll.kernel32.GetDiskFreeSpaceExW(
                    ctypes.c_wchar_p(drive),
                    ctypes.byref(free_bytes),
                    ctypes.byref(total_bytes),
                    ctypes.byref(free_bytes_call)
                )
                
                if result:
                    total_gb = total_bytes.value / (1024 ** 3)
                    used_gb = (total_bytes.value - free_bytes.value) / (1024 ** 3)
                    
                    if total_bytes.value > 0:
                        percentage = (used_gb / total_gb) * 100
                    else:
                        percentage = 0
                    
                    disk_info.append({
                        'drive': drive,
                        'total_gb': round(total_gb, 2),
                        'used_gb': round(used_gb, 2),
                        'free_gb': round(free_bytes.value / (1024 ** 3), 2),
                        'percentage': round(percentage, 2)
                    })
            except:
                continue
        
        return disk_info
    
    def display_info(self):
        print("=" * 60)
        print(f"СИСТЕМНЫЙ МОНИТОР")
        print(f"Время: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)
        
        cpu_usage = self.get_cpu_usage()
        print(f"\n1) ЗАГРУЗКА CPU:")
        print(f"   Загрузка процессора: {cpu_usage}%")
        
        memory = self.get_memory_usage()
        print(f"\n2) ОПЕРАТИВНАЯ ПАМЯТЬ:")
        print(f"   Всего: {memory['total_mb']:.2f} MB ({memory['total_mb']/1024:.2f} GB)")
        print(f"   Использовано: {memory['used_mb']:.2f} MB ({memory['percentage']:.1f}%)")
        print(f"   Свободно: {memory['available_mb']:.2f} MB")
        
        disks = self.get_disk_usage()
        print(f"\n3) ЗАГРУЖЕННОСТЬ ДИСКОВ:")
        for disk in disks:
            print(f"   Диск {disk['drive']}:")
            print(f"     Всего: {disk['total_gb']:.2f} GB")
            print(f"     Использовано: {disk['used_gb']:.2f} GB")
            print(f"     Свободно: {disk['free_gb']:.2f} GB")
            print(f"     Загружнность: {disk['percentage']:.1f}%")
        
        print("\n" + "=" * 60)

def main():

    monitor = SystemMonitor()
    
    print("Системный монитор запущен")
    print("Для выхода нажмите Ctrl+C\n")
    
    try:
        while True:
            monitor.display_info()
            
            print("\n Обновление через 2 секунды...")
            time.sleep(2)
            
            os.system('cls' if os.name == 'nt' else 'clear')
            
    except KeyboardInterrupt:
        print("\n\n Мониторинг остановлен пользователем")

if __name__ == "__main__":
    main()
