#!/system/bin/sh
# One line per sample, on the host via adb exec-out. No game data writes.
uid=$(cmd package list packages -U local.fnv.runtime | awk '$1=="package:local.fnv.runtime"{sub("uid:","",$2);print $2;exit}')
[ -n "$uid" ] || exit 1
pid=$(pidof -s local.fnv.runtime)
[ -n "$pid" ] || exit 2
echo 'time,boot_s,session,window,block,flags,current_uA,voltage_uV,battery_dC,charging,mid_kHz,big_kHz,mid_cap,big_cap,gpu_ns,skin_c'
p=/sys/devices/system/cpu/cpufreq
b=/sys/class/power_supply/battery
f='/sdcard/New Vegas/port/sweep26.tsv'
i=0
while [ -r /proc/$pid/status ] && [ "$i" -lt 900 ]; do
    read -r boot rest < /proc/uptime
    row=$(tail -1 "$f" 2>/dev/null)
    set -- $row
    gpu=$(dumpsys gpu --gpuwork | awk -v u="$uid" '$1==0 && $2==u{print $3;exit}')
    temp=$(dumpsys thermalservice | awk '/Current temperatures from HAL:/{ok=1} ok && /mName=VIRTUAL-SKIN,/{split($0,a,"mValue=");split(a[2],b,",");print b[1];exit}')
    echo "$(date +%s),$boot,$1,$2,$3,$5,$(cat $b/current_now),$(cat $b/voltage_now),$(cat $b/temp),$(cat $b/status),$(cat $p/policy4/scaling_cur_freq),$(cat $p/policy6/scaling_cur_freq),$(cat $p/policy4/scaling_max_freq),$(cat $p/policy6/scaling_max_freq),$gpu,$temp"
    if [ "$3" = 10 ] && [ "$4" = 10 ]; then exit; fi
    i=$((i+1))
    sleep 2
done
