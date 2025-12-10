from django.views.decorators.cache import never_cache
from .decoradores import login_requerido
from django.shortcuts import render, redirect
from django.http import HttpResponse
from .models import Practica, Post
from .forms import EditPerfilForm


def PrimVist(request):
    return render(request,'Nuevo Documento de texto.html')

def nosotros(request):
    return render(request,'nosotros.html')

def home(request):
    response = render(request, "home.html")
    response['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    response['Pragma'] = 'no-cache'
    response['Expires'] = '0'
    return response

def generos(request):
    return render(request,'generos.html')


@login_requerido
def post(request):
    """
    Vista para mostrar TODOS los posts
    """
    print("\n" + "="*70)
    print(" EJECUTANDO: views.post() - Vista de posts general")
    print("="*70)
    
    # 1. OBTENER TODOS LOS POSTS con información del autor
    try:
        # Incluir el autor en la consulta para evitar N+1 queries
        todos_posts = Post.objects.select_related('author').all()
        print(f" Total posts en BD: {todos_posts.count()}")
        
        if todos_posts.count() == 0:
            print(" No hay posts en la base de datos")
        else:
            print("\n LISTA COMPLETA DE POSTS:")
            for p in todos_posts:
                print(f"   [{p.id}] '{p.title[:30]}...'")
                print(f"       Autor: {p.author.username if p.author else 'N/A'}")
                print(f"       Fecha: {p.created_at}")
                print()
    
        
    except Exception as e:
        print(f" ERROR obteniendo posts: {e}")
        import traceback
        traceback.print_exc()
        todos_posts = []
    
    
    posts_ordenados = todos_posts.order_by('-created_at')
    
    
    total = posts_ordenados.count()
    
    print(f"\n Enviando a plantilla: {total} posts")
    if total > 0:
        print(f"   Más reciente: '{posts_ordenados[0].title}'")
        print(f"   Más antiguo: '{posts_ordenados[total-1].title}'")

    context = {
        'posts': posts_ordenados, 
        'total_posts': total,
        'es_mi_perfil': False,  
    }

    print(f"\n Contexto enviado a plantilla:")
    print(f"   Variable 'posts': {len(posts_ordenados)} elementos")
    print(f"   Variable 'es_mi_perfil': {context['es_mi_perfil']}")
    
    print("="*70)
    print("✅ Vista completada")
    print("="*70 + "\n")
    
    
    
    
    return render(request, 'post.html', context)





@login_requerido
def newPost(request):
    if request.method == 'POST':
        
        print("\n" + "="*60)
        print("📝 NUEVO POST - INICIANDO...")
        print("="*60)
        
        usuario_id = request.session.get('user_id')
        print(f"📋 Usuario ID en sesión: {usuario_id}")
        
        if not usuario_id:
            print("❌ ERROR: No hay usuario en sesión")
            return HttpResponse("No hay usuario logueado", status=401)
        

        try:
            
            usuario = Practica.objects.get(id=usuario_id)
            print(f"👤 Usuario: {usuario.username} (ID: {usuario.id})")
            
            # Mostrar datos del formulario
            print("\n📋 Datos recibidos del formulario:")
            datos_form = {
                'postType': request.POST.get('postType'),
                'title': request.POST.get('title'),
                'genre': request.POST.get('genre'),
                'tags': request.POST.get('tags'),
                'content': request.POST.get('content'),
                'image': request.POST.get('image')
            }
            
            for key, value in datos_form.items():
                print(f"   {key}: {value if value else '(vacío)'}")
            
            
            print("\n Creando post en la base de datos...")
        
            
            post = Post.objects.create(
                post_type=request.POST.get('postType'),
                title=request.POST.get('title'),
                genre=request.POST.get('genre'),
                tags=request.POST.get('tags'),
                content=request.POST.get('content'),
                image_url=request.POST.get('image'),
                author=usuario 
            )
            
            
            print(f"\n¡POST CREADO EXITOSAMENTE!")
            print(f"   ID: {post.id}")
            print(f"   Título: {post.title}")
            print(f"   Autor: {post.author.username}")
            print(f"   Fecha: {post.created_at}")
            print("="*60 + "\n")
            
            # Redirigir a la vista de posts
            return redirect('post')
            
        except Practica.DoesNotExist:
            print(" ERROR: Usuario no existe en BD")
            request.session.flush()
            return redirect('login')
            
        except Exception as e:
            print(f" ERROR CRÍTICO: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            print("="*60 + "\n")
            
            
            return HttpResponse(f"""
                <div style="padding: 20px; font-family: Arial;">
                    <h2 style="color: #dc3545;">Error al crear el post</h2>
                    <p><strong>Error:</strong> {e}</p>
                    <p>Por favor, intenta de nuevo.</p>
                    <a href="/newPost/" style="color: #0d6efd;">← Volver al formulario</a>
                </div>
            """, status=400)

    
    return render(request, 'newPost.html')





@never_cache
@login_requerido
def perfil(request):
    

    user_id = request.session.get("user_id")
    
    
    usuario = Practica.objects.get(id=user_id)
    
    
    mis_posts = Post.objects.filter(author=usuario).order_by('-created_at')
    
    
    context = {
        "usuario": usuario,
        "mis_posts": mis_posts,
        "es_mi_perfil": True,
    }
    
    return render(request, "perfil.html", context)



@never_cache
@login_requerido
def editPerfil(request):
    user_id = request.session.get("user_id")

    try:
        usuario = Practica.objects.get(id=user_id)
    except Practica.DoesNotExist:
        return redirect("login")

    if request.method == "POST":
        
        form = EditPerfilForm(request.POST, instance=usuario)
        if form.is_valid():
            form.save()
            return redirect("perfil")  
    else:
        form = EditPerfilForm(instance=usuario)

    return render(request, "editPerfil.html", {"form": form, "usuario": usuario})




def header(request):
    return render(request,'header.html')

def sideBar(request):
    return render(request,'sideBar.html')

def SegunVist(request):
    return render(request,'moreinfo.html')

def TercerVist(request):
    return render(request,'pag-3.html')




@never_cache
def registro(request):
    if request.method == "GET":
        return render(request, "registro.html")

    if request.method == "POST":
        usern = request.POST.get("username")
        passw1 = request.POST.get("password1")
        passw2 = request.POST.get("password2")
        email = request.POST.get("email", "") 

        if Practica.objects.filter(username=usern).exists():
            sms = "El nombre de usuario ya existe"
            info = {
                'infosms': sms
            }
            return render(request, "registro.html", info)

        if passw1 == passw2:
            
            Practica.objects.create(
                username=usern,
                password=passw2,
                email=email 
            )
            return redirect("login")

        sms = "Las contraseñas no coinciden"
        return render(request, "registro.html", {'infosms': sms})




@never_cache
def login(request):

    
    if request.method == "GET":
        return render(request, "login.html")

    if request.method == "POST":
        user = request.POST.get("txtusuario")
        password = request.POST.get("txtpassword")

        try:
            usuario = Practica.objects.get(username=user)

            if usuario.password == password:
                

                request.session['user_id'] = usuario.id
                request.session['username'] = usuario.username
                # Redirigir a home
                return redirect("home")
            else:
                return render(request, "login.html", {
                    "error": "Contraseña incorrecta"
                })

        except Practica.DoesNotExist:
            return render(request, "login.html", {
                "error": "El usuario no existe"
            })



@never_cache
def cerrarSesion(request):
    request.session.flush()
    response = redirect("login")
    # Bloquear caché
    response['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    response['Pragma'] = 'no-cache'
    response['Expires'] = '0'
    return response

from django.http import JsonResponse

def check_session(request):
    """Vista para que JavaScript verifique si hay sesión activa"""
    is_authenticated = 'user_id' in request.session
    return JsonResponse({
        'authenticated': is_authenticated,
        'username': request.session.get('username', '')
    })



@login_requerido
def editPost(request, post_id):
    """
    Vista para editar un post existente
    SOLO el autor puede editar su propio post
    """
    print(f"\n EDITAR POST - ID: {post_id}")
    
    try:
        # 1. Obtener el post
        post = Post.objects.get(id=post_id)
        print(f"   Post encontrado: '{post.title}'")
        print(f"   Autor: {post.author.username} (ID: {post.author.id})")
        
        # 2. Obtener usuario actual
        usuario_actual_id = request.session.get('user_id')
        usuario_actual = Practica.objects.get(id=usuario_actual_id)
        print(f"   Usuario actual: {usuario_actual.username} (ID: {usuario_actual.id})")
        
        # 3. Verificar que el usuario es el autor
        if post.author.id != usuario_actual.id:
            print(f"    PERMISO DENEGADO: Usuario no es el autor")
            return HttpResponse(
                "<h2>Acceso denegado</h2><p>No tienes permiso para editar este post.</p>",
                status=403
            )
        
        print(f"    PERMISO CONCEDIDO - Usuario es el autor")
        
        
        if request.method == 'POST':
            print(f"   Recibiendo datos de edición...")
            
            
            post.post_type = request.POST.get('postType', post.post_type)
            post.title = request.POST.get('title', post.title)
            post.genre = request.POST.get('genre', post.genre)
            post.tags = request.POST.get('tags', post.tags)
            post.content = request.POST.get('content', post.content)
            post.image_url = request.POST.get('image', post.image_url)
            
            post.save()
            print(f"    Post actualizado - Nuevo título: '{post.title}'")
            
            
            return redirect('perfil')
        
        
        print(f"    Mostrando formulario de edición (GET)")
        
        context = {
            'post': post,
        }
        
        return render(request, 'editPost.html', context)
        
    except Post.DoesNotExist:
        print(f"   Post no encontrado")
        return HttpResponse("Post no encontrado", status=404)
    except Practica.DoesNotExist:
        print(f"    Usuario no encontrado")
        return redirect('login')
    except Exception as e:
        print(f"    Error inesperado: {e}")
        import traceback
        traceback.print_exc()
        return HttpResponse(f"Error: {e}", status=400)
    





@login_requerido
def elimPost(request, post_id):
    """
    Vista para eliminar un post
    SOLO el autor puede eliminar su propio post
    """
    print(f"\n🗑️ ELIMINAR POST - ID: {post_id}")
    
    try:
        # 1. Obtener el post
        post = Post.objects.get(id=post_id)
        print(f"   Post encontrado: '{post.title}'")
        print(f"   Autor: {post.author.username}")
        
        # 2. Obtener usuario actual
        usuario_actual_id = request.session.get('user_id')
        usuario_actual = Practica.objects.get(id=usuario_actual_id)
        print(f"   Usuario actual: {usuario_actual.username}")
        
        # 3. Verificar que el usuario es el autor
        if post.author.id != usuario_actual.id:
            print(f"   ❌ PERMISO DENEGADO: Usuario no es el autor")
            return HttpResponse(
                "<h2>Acceso denegado</h2><p>No tienes permiso para eliminar este post.</p>",
                status=403
            )
        
        print(f"   ✅ PERMISO CONCEDIDO - Usuario es el autor")
        
        # 4. Si es POST, eliminar el post
        if request.method == 'POST':
            print(f"   🗑️ Eliminando post...")
            
            # Guardar información para el mensaje
            post_title = post.title
            post.delete()
            
            print(f"   ✅ Post '{post_title}' eliminado permanentemente")
            
            # Redirigir al perfil del usuario
            return redirect('perfil')
        
        # 5. Si es GET, mostrar página de confirmación
        print(f"   📋 Mostrando página de confirmación (GET)")
        
        context = {
            'post': post,
        }
        return render(request, 'elimPost.html', context)
        
    except Post.DoesNotExist:
        print(f"   ❌ Post no encontrado")
        return HttpResponse("Post no encontrado", status=404)
    except Practica.DoesNotExist:
        print(f"   ❌ Usuario no encontrado")
        return redirect('login')
    except Exception as e:
        print(f"   ❌ Error inesperado: {e}")
        import traceback
        traceback.print_exc()
        return HttpResponse(f"Error: {e}", status=400)