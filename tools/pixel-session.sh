#!/system/bin/sh
# Run as adb shell from a private session directory on the Pixel 7.
# Monitor one launch only. Leave files available after the process exits.
umask 077
pkg=local.fnv.runtime
uid=$(cmd package list packages -U "$pkg" | awk '$1=="package:local.fnv.runtime"{sub("uid:","",$2);print $2}')
[ -n "$uid" ] || exit 1
echo "waiting uid=$uid"
if [ "$1" = --check ]; then
    pid=$$
else
    n=0
    while ! pid=$(pidof -s "$pkg"); do
        n=$((n+1))
        [ "$n" -lt 1800 ] || exit 0
        sleep 2
    done
fi
echo "sampling pid=$pid"
echo 'boot_s,rss_kib,gpu_active_ns,gpu_pct,skin_c,thermal,battery_deci_c,battery_pct,usb,cur0_khz,max0_khz,cur4_khz,max4_khz,cur6_khz,max6_khz' > sensors.csv
previous=
while [ -r "/proc/$pid/status" ]; do
    read -r now rest < /proc/uptime
    rss=$(awk '/^VmRSS:/{print $2}' /proc/"$pid"/status)
    gpu=$(dumpsys gpu --gpuwork | awk -v u="$uid" '$1==0 && $2==u{print $3;exit}')
    pct=$(awk -v a="$gpu" -v b="$previous" -v t="$now" -v p="$last" 'BEGIN {
        if(length(a) && length(b) && a+0>=b+0 && t>p) printf "%.2f",(a-b)/1e7/(t-p)
    }')
    previous=$gpu
    last=$now
    thermal=$(dumpsys thermalservice | awk '/Thermal Status:/{s=$NF}
        /mName=VIRTUAL-SKIN, mStatus=/{split($0,a,"mValue=");split(a[2],b,",");v=b[1]}
        END{print v "," s}')
    battery=$(dumpsys battery | awk '$1=="temperature:"{t=$2} $1=="level:"{l=$2}
        /USB powered:/{u=$3} END{print t "," l "," u}')
    clocks=
    for i in 0 4 6; do
        for field in cur max; do
            value=
            read -r value < /sys/devices/system/cpu/cpufreq/policy$i/scaling_${field}_freq
            clocks="$clocks,$value"
        done
    done
    echo "$now,$rss,$gpu,$pct,$thermal,$battery$clocks" >> sensors.csv
    [ "$1" = --check ] && break
    sleep 5
done
if [ "$1" != --check ]; then
    cat "/sdcard/New Vegas/port/log.txt" > game.log
fi
echo "finished pid=$pid"
