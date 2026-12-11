import flet as ft
from datetime import time
import flet_notifications as ftn

from datetime import datetime , timedelta
import json

def main(page : ft.Page):
    page.title = "To Do List"
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    bg = "#E8DEFF"
    page.bgcolor = bg
    page.padding = ft.Padding.only(top=20)
    checked = False
    alarm = False
    
    notifications = ftn.Notifications(
        windows_app_name="To_Do_app"
    )
    
    
          
    
    to_do = ft.ListView(expand=True , padding = 10 , spacing = 10)
    
    task_time = dict()

    
    
    
    
    with open("task.json" , "r") as f_read:
        p_data = json.load(f_read)
        
    previous_data = p_data
    
    
    
    
    
    def store_task(task , time , checked , alarm):
        new_data = {"task" : task,
                    "time" : str(time),
                    "checked" : checked,
                    "alarm" : alarm}
        
        p_data.append(new_data)
        
        with open("task.json" , "w") as n_file:
            json.dump(p_data , n_file , indent=4)
   


    page.add(ft.Container(height=70 ,
                        width=float("inf") ,
                        bgcolor="#6842D9",
                        alignment=ft.Alignment.CENTER,
                        border_radius=20,
                        padding = 10,
                        content = ft.Column(
                            controls=[
                                ft.Text("To Do List" , color = "#ffffff" , align=ft.Alignment.CENTER , size=30 , weight="Bold"),
                               
                            ]
                        )))
    
    textbox = ft.TextField(hint_text="Enter Task" , height=50 , width=(page.width * 0.7), border_color="white" , focused_border_color="#6842D9" , color = "#211638" , border_radius=10)
    
    
    
    time_picker = ft.TimePicker()
    page.overlay.append(time_picker)

    
    
    def set_time(e , right_icons , value , result):
        if(e.control.value != None):
            time = e.control.value
            
            if(result in right_icons.controls):
                right_icons.controls.remove(result)
                
            right_icons.controls.append(ft.Text(f"{time}" , margin=ft.Margin.only(right=60 , top=-15), no_wrap=True))
            task_time[value] = time_picker.value
            add_rem(time , value)
            store_task(value , time , checked , alarm)
            page.update()
            
            
    async def add_reminder(time  , value):

        await set_notification(
            time,
            value
        )
        
    
            
    def add_rem(time  , value):
        page.run_task(add_reminder, time , value)
    
    
    def open_time_picker(time_picker):
        time_picker.open = True
        page.update()
    
    
    
        
    
    
    
    def add_task(widget , value , result , alarm_state , check):
        
        if(value.strip() == ""):
            pass
        
        else:
            
            time_picker.value = time(0, 0)
            
            text = ft.Text(
        value.strip(),
        size=16,
        weight=ft.FontWeight.W_600,
        color="#331378"
    )
            radio_btn = ft.RadioGroup(
                content=[ft.Radio(value="Set Alarm" , label="Alarm")]
            )
            right_icons = ft.Column(spacing= 0 ,
                                    horizontal_alignment = ft.MainAxisAlignment.END ,
                                    width=100,
                                    controls = [ 
                                ft.Row(
                                    alignment=ft.MainAxisAlignment.END ,
                                    
                                    controls = [ft.IconButton(ft.Icons.ACCESS_TIME
                                                ,icon_color="black" ,
                                                width=30, 
                                                on_click = lambda e : open_time_picker(time_picker )),
                                                
                                            ft.Switch(margin = ft.Margin.only(left=0 , bottom=0),  value=alarm_state , scale=0.6 , width=40  , on_change=lambda e : alarm_switch(e , value)) ,
                                            
                                            ft.IconButton(ft.Icons.DELETE , 
                                                icon_color="black" ,
                                                margin = ft.Margin.only( left=-17), 
                                                on_click = lambda e : delete_task(tile , value)) ]),
                                
                                            
                                            ft.Text("Alarm" , size=10 , margin=ft.Margin.only(left=-50 , top=-10) , text_align=ft.TextAlign.LEFT),
                                            result])
            
            
            
            tile = ft.ListTile(bgcolor="#FFFFFF",
                                min_height=60,
                                enable_feedback=True,
                                
                
                                leading = ft.Checkbox(
                                                value=check,
                                                active_color="#6842D9",
                                                check_color="#FFFFFF",
                                                on_change = lambda e : complete_task(text , e))  ,
                            title = text , shape = ft.RoundedRectangleBorder(radius=10) , 
                            trailing=right_icons)
            widget.controls.append(tile)
            
            time_picker.on_change = lambda e : set_time(e , right_icons , value , result)
            textbox.value = ""
            return right_icons
            
    
    
    async def set_task_alarm(task_id, task_name, selected_time):
    
            # Ask for notification permission
            
            count = 0
            for task in p_data:
                if(task["task"] == task_id):
                    count += 1
                    
            for i in range(count):
                id = task_id+str(i)
            
            notification_id = int("".join(str(ord(char)) for char in id))
            
            print(notification_id)
            print("length : ",len(str(notification_id)))
            print(type(notification_id))
            
            n_id = str(notification_id)
            
            notification_id = int(n_id[:4] + n_id[-2:])
            
            print(notification_id)
            allowed = await notifications.request_permissions()
    
            if not allowed:
                print("Notification permission denied")
                return
    
            # Check exact alarm permission
            if not await notifications.can_schedule_exact_alarms():
                granted = await notifications.request_exact_alarm_permission()
    
                if not granted:
                    print("Exact alarm permission not granted")
                    return
    
            # Calculate next alarm time
            now = datetime.now()
    
            alarm_datetime = datetime.combine(
                now.date(),
                selected_time
            )
    
            if alarm_datetime <= now:
                alarm_datetime += timedelta(days=1)
    
            # Schedule alarm
            await notifications.schedule(
                id=notification_id,
                when=alarm_datetime,
                title="To-Do Reminder",
                body=f"Time to complete: {task_name}",
                schedule_mode=ftn.AndroidScheduleMode.EXACT_ALLOW_WHILE_IDLE
            )
    
            print("Alarm successfully scheduled!")
    
    
    async def cancel_task_alarm(task_id):
        count = 0
        for task in p_data:
            if(task["task"] == task_id):
                count += 1
                
        id = task_id                    
        for i in range(count):
            id = task_id+str(i)
                    
        notification_id = int("".join(str(ord(char)) for char in id))
        
        n_id = str(notification_id)
                    
        notification_id = int(n_id[:4] + n_id[-2:])
        await notifications.cancel(notification_id)
    
        print("Alarm cancelled!")
        
    for i in range(len(previous_data)):
        task = previous_data[i]
        result = ft.Text( task["time"], size=10 , margin=ft.Margin.only(right=63 , top=-15), no_wrap=True , color="#320564")
        alarm_state = task["alarm"]
        check_box_state = task["checked"]
        info = add_task(to_do , task["task"] , result , alarm_state , check_box_state)
        
        # if(task["alarm"] == True):
        #     page.run_task(
        #     set_task_alarm,
        #     task["task"],
        #     task["task"],
        #     datetime.strptime(task["time"], "%H:%M:%S").time()
        #     )  
            
        
                 
        
    
    def alarm_switch(e, value):
        
                
        
        
        for i, task in enumerate(p_data):

            if task["task"] == value:
                
                with open("task.json" ,"w") as file:
                    json.dump(p_data , file , indent=4)
                
                
                
                task_id = value
                    
                    
                

                if e.control.value:

                    task["alarm"] = True

                    selected_time = datetime.strptime(
                        task["time"], "%H:%M:%S"
                    ).time()

                    page.run_task(
                        set_task_alarm,
                        task_id,
                        value,
                        selected_time
                    )

                else:

                    task["alarm"] = False

                    page.run_task(
                        cancel_task_alarm,
                        task_id
                    )

                break

        with open("task.json", "w") as new_file:
            json.dump(p_data, new_file, indent=4)

                
        
    def complete_task(text , e):
        
        if (e.control.value):
            nonlocal checked
            text.style = ft.TextStyle(decoration=ft.TextDecoration.LINE_THROUGH)
            
            checked = e.control.value
            
            for task in p_data:
                if(task["task"] == text.value):
                    task["checked"] = e.control.value
                    break
                
            with open("task.json" , "w") as new_file:
                json.dump(p_data , new_file , indent=4)
        
        else: 
            text.style = ft.TextStyle(decoration=ft.TextDecoration.NONE)
            
            
        page.update()
        
    def delete_task(widget , text):
        to_do.controls.remove(widget)
        
        nonlocal p_data
        for i in range(len(p_data)):
            task = p_data[i]
            
            
            if(task["task"] == text):
                
                
                if(task["alarm"] == True):
                    page.run_task(
                            cancel_task_alarm,
                            task["task"]
                        )
                p_data.remove(task)
                break
            
        with open("task.json" , "w") as new_file:
            json.dump(p_data , new_file , indent=4)
        
    
    
    
    add_task_btn = ft.FloatingActionButton(
    icon=ft.Icons.ADD,
    bgcolor="#6842D9",
    foreground_color="#FFFFFF",
    elevation=5,
    tooltip="Add new task",
    on_click = lambda _ : add_task(to_do , textbox.value , ft.Text("No time Selected" , size=10) , False , False)
)
    page.add(ft.Container(height=100 , width=float("inf") , bgcolor="#9379E2" ,padding=23,border_radius=15,
                        content=ft.Row(controls=[textbox,add_task_btn])))
    
    page.add(ft.Container(height=500 , width=float("inf") , bgcolor="#9379E2" , content=to_do , border_radius=15 , padding=10))
    
    # Inside main()
    next_notification_id = 1

    async def set_notification(selected_time, task_text):

        nonlocal next_notification_id

        # Request Android notification permission
        allowed = await notifications.request_permissions()

        if not allowed:
            print("Notification permission denied")
            return

        # Create today's selected time
        now = datetime.now()

        notification_time = now.replace(
            hour=selected_time.hour,
            minute=selected_time.minute,
            second=0,
            microsecond=0
        )

        # If selected time has passed, schedule for tomorrow
        if notification_time <= now:
            notification_time += timedelta(days=1)

        # Give every notification a unique ID
        notification_id = next_notification_id
        next_notification_id += 1

        await notifications.schedule(
            id=notification_id,
            when=notification_time,
            title="To-Do Reminder 💜",
            body=f"Heyyy! It's time to {task_text}"
        )

        print("Notification scheduled:", notification_time)
            
    
    
    
    
    

ft.run(main)
