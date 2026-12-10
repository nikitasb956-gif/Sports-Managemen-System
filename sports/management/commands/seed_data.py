from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta, date
from sports.models import (
    UserProfile, Sport, Team, TeamMembership,
    TrainingSchedule, Attendance, SportsEvent, Performance
)

class Command(BaseCommand):
    help = 'Seeds sample data for Sports Management System (Admin, Coaches, Players, Teams, Events, Performance)'

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE("Initializing sample data seeding..."))

        # 1. Create Admin
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@collegesports.edu',
                'first_name': 'Sports',
                'last_name': 'Director',
                'is_staff': True,
                'is_superuser': True
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
        UserProfile.objects.get_or_create(
            user=admin_user,
            defaults={
                'role': 'ADMIN',
                'phone': '+91 9876543200',
                'gender': 'M',
                'specialization_or_position': 'Sports Director & Admin'
            }
        )
        self.stdout.write(self.style.SUCCESS("[OK] Admin created: admin / admin123"))

        # 2. Create Coaches
        coaches_data = [
            {'username': 'coach_sharma', 'first': 'Rajesh', 'last': 'Sharma', 'email': 'sharma@sports.edu', 'spec': 'Head Cricket Coach', 'gender': 'M'},
            {'username': 'coach_john', 'first': 'John', 'last': 'Mathews', 'email': 'john@sports.edu', 'spec': 'UEFA Licensed Football Coach', 'gender': 'M'},
            {'username': 'coach_anita', 'first': 'Anita', 'last': 'Deshmukh', 'email': 'anita@sports.edu', 'spec': 'National Basketball Coach', 'gender': 'F'},
        ]
        coach_profiles = {}
        for c in coaches_data:
            user, created = User.objects.get_or_create(
                username=c['username'],
                defaults={'email': c['email'], 'first_name': c['first'], 'last_name': c['last']}
            )
            if created:
                user.set_password('coach123')
                user.save()
            profile, _ = UserProfile.objects.get_or_create(
                user=user,
                defaults={
                    'role': 'COACH',
                    'phone': '+91 987650000' + str(len(coach_profiles)),
                    'gender': c['gender'],
                    'specialization_or_position': c['spec'],
                    'address': 'College Staff Quarters, Block B'
                }
            )
            coach_profiles[c['username']] = profile
        self.stdout.write(self.style.SUCCESS("[OK] Coaches created: coach_sharma, coach_john, coach_anita (password: coach123)"))

        # 3. Create Sports
        sports_data = [
            {'name': 'Cricket', 'cat': 'OUTDOOR', 'desc': 'Standard T20 and One-Day cricket formats with college turf pitch.', 'members': 15},
            {'name': 'Football', 'cat': 'OUTDOOR', 'desc': 'Full pitch 11-a-side football competitions and inter-college league.', 'members': 18},
            {'name': 'Basketball', 'cat': 'INDOOR', 'desc': 'Full court FIBA regulation hardwood indoor basketball arena.', 'members': 12},
            {'name': 'Badminton', 'cat': 'INDOOR', 'desc': 'Four synthetic indoor badminton courts with LED stadium lighting.', 'members': 8},
            {'name': 'Athletics', 'cat': 'OUTDOOR', 'desc': '400m synthetic running track, long jump pit, and field events.', 'members': 20},
        ]
        sports_dict = {}
        for s in sports_data:
            sport_obj, _ = Sport.objects.get_or_create(
                name=s['name'],
                defaults={
                    'category_type': s['cat'],
                    'description': s['desc'],
                    'max_team_members': s['members'],
                    'rules': 'College Sports Board standard athletic code.'
                }
            )
            sports_dict[s['name']] = sport_obj
        self.stdout.write(self.style.SUCCESS("[OK] Sports categories created."))

        # 4. Create Teams
        teams_data = [
            {'name': 'Royal Strikers', 'sport': 'Cricket', 'coach': 'coach_sharma', 'desc': 'Varsity college cricket team representing in zonal tournaments.'},
            {'name': 'Thunderbolts FC', 'sport': 'Football', 'coach': 'coach_john', 'desc': 'College senior football squad.'},
            {'name': 'Dunk Kings', 'sport': 'Basketball', 'coach': 'coach_anita', 'desc': 'Men & Women collegiate basketball division.'},
            {'name': 'Smashers Club', 'sport': 'Badminton', 'coach': 'coach_anita', 'desc': 'College singles and doubles badminton team.'},
        ]
        teams_dict = {}
        for t in teams_data:
            team_obj, _ = Team.objects.get_or_create(
                name=t['name'],
                defaults={
                    'sport': sports_dict[t['sport']],
                    'coach': coach_profiles[t['coach']],
                    'description': t['desc']
                }
            )
            teams_dict[t['name']] = team_obj
        self.stdout.write(self.style.SUCCESS("[OK] Teams created."))

        # 5. Create Players
        players_data = [
            {'username': 'player_rohit', 'first': 'Rohit', 'last': 'Verma', 'team': 'Royal Strikers', 'pos': 'Opening Batsman', 'num': 45, 'capt': True},
            {'username': 'player_virat', 'first': 'Virat', 'last': 'Koli', 'team': 'Royal Strikers', 'pos': 'Top Order Batsman', 'num': 18, 'capt': False},
            {'username': 'player_jasprit', 'first': 'Jasprit', 'last': 'Bumra', 'team': 'Royal Strikers', 'pos': 'Fast Bowler', 'num': 93, 'capt': False},
            {'username': 'player_leo', 'first': 'Leo', 'last': 'Fernandez', 'team': 'Thunderbolts FC', 'pos': 'Forward / Striker', 'num': 10, 'capt': True},
            {'username': 'player_marcus', 'first': 'Marcus', 'last': 'Silva', 'team': 'Thunderbolts FC', 'pos': 'Goalkeeper', 'num': 1, 'capt': False},
            {'username': 'player_kevin', 'first': 'Kevin', 'last': 'Patel', 'team': 'Thunderbolts FC', 'pos': 'Center Midfielder', 'num': 8, 'capt': False},
            {'username': 'player_kobe', 'first': 'Kobe', 'last': 'Nair', 'team': 'Dunk Kings', 'pos': 'Shooting Guard', 'num': 24, 'capt': True},
            {'username': 'player_stephen', 'first': 'Stephen', 'last': 'Curry', 'team': 'Dunk Kings', 'pos': 'Point Guard', 'num': 30, 'capt': False},
            {'username': 'player_saina', 'first': 'Saina', 'last': 'Iyer', 'team': 'Smashers Club', 'pos': 'Singles Specialist', 'num': 7, 'capt': True},
        ]
        player_profiles = {}
        for p in players_data:
            user, created = User.objects.get_or_create(
                username=p['username'],
                defaults={'email': f"{p['username']}@collegemail.com", 'first_name': p['first'], 'last_name': p['last']}
            )
            if created:
                user.set_password('player123')
                user.save()
            profile, _ = UserProfile.objects.get_or_create(
                user=user,
                defaults={
                    'role': 'PLAYER',
                    'phone': '+91 99887766' + str(len(player_profiles)),
                    'gender': 'F' if p['first'] in ['Saina'] else 'M',
                    'date_of_birth': date(2003, 5, 12),
                    'blood_group': 'B+',
                    'emergency_contact': '+91 9123456780',
                    'specialization_or_position': p['pos'],
                    'address': 'Campus Hostel, Wing C'
                }
            )
            player_profiles[p['username']] = profile

            # Assign to team
            team_obj = teams_dict[p['team']]
            TeamMembership.objects.get_or_create(
                team=team_obj,
                player=profile,
                defaults={
                    'jersey_number': p['num'],
                    'position': p['pos'],
                    'is_captain': p['capt']
                }
            )
        self.stdout.write(self.style.SUCCESS("[OK] Players created & enrolled in teams (password: player123)"))

        # 6. Create Training Schedules
        today = timezone.now().date()
        schedules_data = [
            {'team': 'Royal Strikers', 'title': 'Net Practice & Bowling Length Drills', 'date': today - timedelta(days=2), 'start': '07:00', 'end': '09:30', 'venue': 'Main Cricket Ground - Net 3', 'status': 'COMPLETED'},
            {'team': 'Royal Strikers', 'title': 'Match Simulation & Fielding Practice', 'date': today + timedelta(days=2), 'start': '06:30', 'end': '09:00', 'venue': 'Main Cricket Oval', 'status': 'SCHEDULED'},
            {'team': 'Thunderbolts FC', 'title': 'High-Intensity Tactical Conditioning', 'date': today - timedelta(days=1), 'start': '16:00', 'end': '18:00', 'venue': 'Football Turf Ground', 'status': 'COMPLETED'},
            {'team': 'Thunderbolts FC', 'title': 'Corner Kicks & Set-Piece Drills', 'date': today + timedelta(days=3), 'start': '16:30', 'end': '18:30', 'venue': 'Football Turf Ground', 'status': 'SCHEDULED'},
            {'team': 'Dunk Kings', 'title': 'Free Throw & Zone Defense Drills', 'date': today + timedelta(days=1), 'start': '17:00', 'end': '19:00', 'venue': 'Indoor Basketball Stadium', 'status': 'SCHEDULED'},
            {'team': 'Smashers Club', 'title': 'Footwork & Smash Accuracy Training', 'date': today + timedelta(days=4), 'start': '06:00', 'end': '08:00', 'venue': 'Indoor Badminton Court 1 & 2', 'status': 'SCHEDULED'},
        ]
        created_schedules = []
        for s in schedules_data:
            sch, _ = TrainingSchedule.objects.get_or_create(
                team=teams_dict[s['team']],
                title=s['title'],
                date=s['date'],
                defaults={
                    'start_time': s['start'],
                    'end_time': s['end'],
                    'venue_or_ground': s['venue'],
                    'status': s['status'],
                    'created_by': admin_user
                }
            )
            created_schedules.append(sch)
        self.stdout.write(self.style.SUCCESS("[OK] Training schedules created."))

        # 7. Create Attendance for completed schedules
        for sch in created_schedules:
            if sch.status == 'COMPLETED':
                members = sch.team.memberships.all()
                for idx, m in enumerate(members):
                    status_choice = 'PRESENT' if idx != 2 else 'LATE'
                    Attendance.objects.get_or_create(
                        training_schedule=sch,
                        player=m.player,
                        defaults={
                            'status': status_choice,
                            'remarks': 'Active participation' if status_choice == 'PRESENT' else 'Traffic delay',
                            'marked_by': admin_user
                        }
                    )
        self.stdout.write(self.style.SUCCESS("[OK] Sample attendance recorded."))

        # 8. Create Sports Events
        events_data = [
            {
                'title': 'State University Athletic Championship 2026',
                'sport': 'Athletics',
                'type': 'COLLEGE_MEET',
                'start': today + timedelta(days=10),
                'end': today + timedelta(days=13),
                'venue': 'State Olympic Sports Complex',
                'status': 'UPCOMING'
            },
            {
                'title': 'All-India Inter-College Football Cup',
                'sport': 'Football',
                'type': 'TOURNAMENT',
                'start': today + timedelta(days=15),
                'end': today + timedelta(days=20),
                'venue': 'University Football Arena',
                'status': 'UPCOMING'
            },
            {
                'title': 'Zonal Collegiate T20 Cricket Trophy',
                'sport': 'Cricket',
                'type': 'TOURNAMENT',
                'start': today - timedelta(days=10),
                'end': today - timedelta(days=5),
                'venue': 'City Sports Club Ground',
                'status': 'COMPLETED'
            },
        ]
        for ev in events_data:
            event_obj, _ = SportsEvent.objects.get_or_create(
                title=ev['title'],
                defaults={
                    'sport': sports_dict[ev['sport']],
                    'event_type': ev['type'],
                    'start_date': ev['start'],
                    'end_date': ev['end'],
                    'venue': ev['venue'],
                    'status': ev['status'],
                    'description': 'Annual university competition featuring top collegiate athletes.'
                }
            )
            # Add teams if applicable
            if ev['sport'] == 'Football':
                event_obj.participating_teams.add(teams_dict['Thunderbolts FC'])
            elif ev['sport'] == 'Cricket':
                event_obj.participating_teams.add(teams_dict['Royal Strikers'])
        self.stdout.write(self.style.SUCCESS("[OK] Sports events created."))

        # 9. Create Performance Evaluations
        perf_data = [
            {'player': 'player_rohit', 'fit': 9.0, 'skill': 9.5, 'tact': 8.5, 'ovr': 9.0, 'str': 'Superb shot timing, high batting strike rate', 'imp': 'Running between wickets in final overs', 'feedback': 'Key opener for the upcoming zonal tournament.'},
            {'player': 'player_virat', 'fit': 9.8, 'skill': 9.2, 'tact': 9.0, 'ovr': 9.3, 'str': 'Peak physical fitness, aggressive chasing under pressure', 'imp': 'Spin bowling variations', 'feedback': 'Consistent match winner.'},
            {'player': 'player_leo', 'fit': 8.8, 'skill': 9.4, 'tact': 9.2, 'ovr': 9.1, 'str': 'Exceptional dribbling, clinical finishing inside the box', 'imp': 'Tracking back on defensive transitions', 'feedback': 'Team captain leading by example.'},
            {'player': 'player_marcus', 'fit': 8.5, 'skill': 8.8, 'tact': 8.2, 'ovr': 8.5, 'str': 'Great reflexes, penalty shot stopping ability', 'imp': 'Long distribution under heavy press', 'feedback': 'Solid goalkeeper display.'},
            {'player': 'player_kobe', 'fit': 9.2, 'skill': 9.0, 'tact': 8.9, 'ovr': 9.0, 'str': 'Fadeaway jump shots, perimeter lockdown defense', 'imp': 'Pass distribution when double-teamed', 'feedback': 'Elite offensive threat.'},
            {'player': 'player_saina', 'fit': 9.5, 'skill': 9.2, 'tact': 9.1, 'ovr': 9.3, 'str': 'Court coverage, powerful smashes down the line', 'imp': 'Backhand cross-court drops', 'feedback': 'Ready for state singles championship.'},
        ]
        for p in perf_data:
            profile = player_profiles[p['player']]
            Performance.objects.get_or_create(
                player=profile,
                assessment_date=today - timedelta(days=2),
                defaults={
                    'fitness_score': p['fit'],
                    'skill_score': p['skill'],
                    'tactical_score': p['tact'],
                    'overall_rating': p['ovr'],
                    'strengths': p['str'],
                    'areas_for_improvement': p['imp'],
                    'feedback': p['feedback'],
                    'assessed_by': admin_user
                }
            )
        self.stdout.write(self.style.SUCCESS("[OK] Performance evaluations seeded."))

        self.stdout.write(self.style.SUCCESS("\n=========================================="))
        self.stdout.write(self.style.SUCCESS("[OK] SAMPLE DATA POPULATION COMPLETED SUCCESSFULLY!"))
        self.stdout.write(self.style.SUCCESS("=========================================="))
        self.stdout.write(self.style.NOTICE("Login Credentials:"))
        self.stdout.write("  - Administrator: username: 'admin', password: 'admin123'")
        self.stdout.write("  - Coach:         username: 'coach_john', password: 'coach123'")
        self.stdout.write("  - Player:        username: 'player_leo', password: 'player123'")
        self.stdout.write(self.style.SUCCESS("=========================================="))
